from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
import io
from PIL import Image
import sys
import os

# Initialize FastAPI app FIRST - before any imports that might fail
app = FastAPI(
    title="Toxic Content Classification API",
    description="API for classifying text and images for toxic content",
    version="1.0.0",
)

# Configure CORS - Allow frontend origins from environment variable
FRONTEND_URLS = os.getenv(
    "FRONTEND_URLS", "http://localhost:5173,http://localhost:3000"
).split(",")

# Add common development URLs
ALLOWED_ORIGINS = [
    "http://localhost:5173",  # Vite default
    "http://localhost:3000",  # React default
    "http://localhost:8080",  # Alternative dev port
    "http://localhost:8081",  # Another alternative
    "http://127.0.0.1:5173",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:8080",
    "http://127.0.0.1:8081",
]

# Add any custom URLs from environment
for url in FRONTEND_URLS:
    url = url.strip()
    if url and url not in ALLOWED_ORIGINS:
        ALLOWED_ORIGINS.append(url)

# In production, you might want to be more restrictive
# For development, we'll allow all origins
if os.getenv("ENVIRONMENT") == "development":
    ALLOWED_ORIGINS = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

print(f"🌐 CORS enabled for origins: {ALLOWED_ORIGINS}")

# Global variables for models
captioner = None
classifier = None
db = None


# Pydantic models for request/response
class TextInput(BaseModel):
    text: str


class ClassificationResult(BaseModel):
    label: str
    confidence: float
    non_toxic_score: float
    toxic_score: float
    input_text: str
    input_type: str


class DatabaseStats(BaseModel):
    total_records: int
    text_inputs: int
    image_inputs: int
    toxic_count: int
    non_toxic_count: int


@app.on_event("startup")
async def startup_event():
    """Initialize models and database on startup."""
    global captioner, classifier, db

    print("🚀 Starting up FastAPI server...")
    print("📦 Loading models...")

    try:
        # Import here to catch errors properly
        from imagecaption import ImageCaptioner
        from classifier_pretrained import ToxicityClassifier
        from database import ToxicityDatabase

        print("📝 Initializing database...")
        db = ToxicityDatabase()
        print("✅ Database initialized!")

        print("🖼️  Loading image captioner...")
        captioner = ImageCaptioner()
        print("✅ Image captioner loaded!")

        print("🔍 Loading toxicity classifier...")
        classifier = ToxicityClassifier()
        print("✅ Toxicity classifier loaded!")

        print("✅ All models and database loaded successfully!")

        # Mount the uploaded images directory for static file serving
        if os.path.exists(db.uploads_dir):
            app.mount("/uploads", StaticFiles(directory=db.uploads_dir), name="uploads")
            print(f"📁 Mounted uploads directory: {db.uploads_dir}")
        else:
            print(
                f"⚠️  Uploads directory will be created on first upload: {db.uploads_dir}"
            )

    except Exception as e:
        print(f"❌ Error loading models: {e}")
        import traceback

        traceback.print_exc()
        print("\n⚠️  Server started but models are not loaded. Check the error above.")
        print("💡 Make sure you have:")
        print("   1. imagecaption.py in the same directory")
        print("   2. classifier_pretrained.py in the same directory")
        print("   3. database.py in the same directory")
        print(
            "   4. All required packages installed (torch, transformers, pillow, pandas)"
        )


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "healthy"
        if (captioner and classifier and db)
        else "models_not_loaded",
        "message": "Toxic Content Classification API is running",
        "models_loaded": {
            "captioner": captioner is not None,
            "classifier": classifier is not None,
            "database": db is not None,
        },
        "endpoints": {
            "classify_text": "/classify-text",
            "classify_image": "/classify-image",
            "get_records": "/records",
            "get_stats": "/stats",
        },
    }


@app.get("/image/{filename}")
async def get_image(filename: str):
    """
    Retrieve an uploaded image by filename.

    Args:
        filename: Name of the image file

    Returns:
        The image file
    """
    if not db:
        raise HTTPException(status_code=503, detail="Database not initialized")

    try:
        image_path = os.path.join(db.uploads_dir, filename)

        if not os.path.exists(image_path):
            raise HTTPException(status_code=404, detail="Image not found")

        return FileResponse(image_path)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving image: {str(e)}")


@app.post("/classify-text", response_model=ClassificationResult)
async def classify_text(input_data: TextInput):
    """
    Classify text for toxicity.

    Args:
        input_data: TextInput object containing the text to classify

    Returns:
        ClassificationResult with label, confidence, and scores
    """
    if not classifier or not db:
        raise HTTPException(
            status_code=503, detail="Models not loaded. Check server startup logs."
        )

    try:
        if not input_data.text or not input_data.text.strip():
            raise HTTPException(status_code=400, detail="Text input cannot be empty")

        # Classify the text
        result = classifier.classify(input_data.text)

        # Store in database
        db.add_record(input_data.text, result, input_type="text")

        # Return result with input text
        return ClassificationResult(
            label=result["label"],
            confidence=result["confidence"],
            non_toxic_score=result["non_toxic_score"],
            toxic_score=result["toxic_score"],
            input_text=input_data.text,
            input_type="text",
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Classification error: {str(e)}")


@app.post("/classify-image", response_model=ClassificationResult)
async def classify_image(file: UploadFile = File(...)):
    """
    Generate caption for uploaded image and classify it for toxicity.
    Also saves the uploaded image to disk.

    Args:
        file: Uploaded image file

    Returns:
        ClassificationResult with caption, label, confidence, and scores
    """
    if not captioner or not classifier or not db:
        raise HTTPException(
            status_code=503, detail="Models not loaded. Check server startup logs."
        )

    try:
        # Validate file type
        if not file.content_type or not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="File must be an image")

        # Read image file
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))

        # Generate unique filename with timestamp
        from datetime import datetime

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        original_filename = file.filename or "image"
        file_extension = os.path.splitext(original_filename)[1] or ".jpg"
        saved_filename = f"{timestamp}_{original_filename}"

        # Save image to uploads directory
        upload_path = os.path.join(db.uploads_dir, saved_filename)
        image.save(upload_path)

        # Generate caption
        caption = captioner.caption_image(image)

        # Classify the caption
        result = classifier.classify(caption)

        # Store in database with image filename
        db.add_record(
            caption, result, input_type="image", image_filename=saved_filename
        )

        # Return result with generated caption
        return ClassificationResult(
            label=result["label"],
            confidence=result["confidence"],
            non_toxic_score=result["non_toxic_score"],
            toxic_score=result["toxic_score"],
            input_text=caption,
            input_type="image",
        )

    except HTTPException:
        raise
    except Exception as e:
        import traceback

        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Image processing error: {str(e)}")


@app.get("/records")
async def get_records(
    input_type: Optional[str] = None,
    label: Optional[str] = None,
    limit: Optional[int] = None,
):
    """
    Get all classification records from the database with optional filters.

    Args:
        input_type: Filter by 'text' or 'image' (optional)
        label: Filter by 'toxic' or 'non-toxic' (optional)
        limit: Limit number of records returned (optional)

    Returns:
        List of all records matching filters
    """
    if not db:
        raise HTTPException(status_code=503, detail="Database not initialized")

    try:
        df = db.get_all_records()

        # Apply filters if provided
        if input_type:
            df = df[df["input_type"] == input_type]

        if label:
            df = df[df["label"] == label]

        if limit:
            df = df.head(limit)

        # Replace NaN values with empty strings for JSON serialization
        df = df.fillna("")

        # Convert to list of dictionaries
        records = df.to_dict(orient="records")

        return {"count": len(records), "records": records}

    except Exception as e:
        import traceback

        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@app.get("/stats", response_model=DatabaseStats)
async def get_stats():
    """
    Get database statistics.

    Returns:
        DatabaseStats with counts of records by type and classification
    """
    if not db:
        raise HTTPException(status_code=503, detail="Database not initialized")

    try:
        stats = db.get_stats()
        return DatabaseStats(**stats)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@app.delete("/records")
async def clear_records():
    """
    Clear all records from the database (use with caution).

    Returns:
        Success message
    """
    if not db:
        raise HTTPException(status_code=503, detail="Database not initialized")

    try:
        import pandas as pd

        df = pd.DataFrame(columns=db.columns)
        df.to_csv(db.csv_path, index=False)

        return {"message": "All records cleared successfully"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
