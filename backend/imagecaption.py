import torch
from transformers import BlipProcessor, BlipForConditionalGeneration
from PIL import Image
import io


class ImageCaptioner:
    def __init__(self, model_name="./blip_model"):  # ← Use local path
        """Initialize BLIP-1 image captioning model."""
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        print(f"Loading BLIP-1 model on {self.device}...")

        self.processor = BlipProcessor.from_pretrained(model_name)
        self.model = BlipForConditionalGeneration.from_pretrained(model_name).to(
            self.device
        )
        self.model.eval()

        print("✓ BLIP-1 model loaded successfully")

    def caption_image(self, image_input):
        """Generate caption for an image."""
        if isinstance(image_input, bytes):
            image = Image.open(io.BytesIO(image_input)).convert("RGB")
        elif isinstance(image_input, str):
            image = Image.open(image_input).convert("RGB")
        elif isinstance(image_input, Image.Image):
            image = image_input.convert("RGB")
        else:
            raise ValueError("Unsupported image input type")

        inputs = self.processor(image, return_tensors="pt").to(self.device)

        with torch.no_grad():
            output = self.model.generate(**inputs, max_length=50, num_beams=5)

        caption = self.processor.decode(output[0], skip_special_tokens=True)
        return caption
