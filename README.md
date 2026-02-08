# Toxic Content Classification System

A full-stack AI-powered application for detecting toxic content in both text and images. The system uses state-of-the-art machine learning models to analyze text input directly or generate captions from images before classification.

## Overview

This application provides real-time toxicity detection with a modern web interface, automated image captioning, and comprehensive classification history tracking.

## Screenshots

<table>
  <tr>
    <td colspan="2">
      <img src="assets/mainimage.png" alt="Main Interface" width="100%">
      <p align="center"><em>Main Interface - Modern dashboard for content classification</em></p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="assets/textTest1.png" alt="Text Classification 1" width="100%">
      <p align="center"><em>Text Classification - Example 1</em></p>
    </td>
    <td width="50%">
      <img src="assets/textTest2.png" alt="Text Classification 2" width="100%">
      <p align="center"><em>Text Classification - Example 2</em></p>
    </td>
  </tr>
  <tr>
    <td colspan="2">
      <img src="assets/testImage3.png" alt="Image Classification" width="100%">
      <p align="center"><em>Image Classification - Upload and analyze</em></p>
    </td>
  </tr>
</table>

## Features

### Core Functionality
- **Text Classification**: Direct toxicity analysis of user-provided text
- **Image Classification**: Automatic caption generation followed by toxicity analysis
- **Classification History**: Complete record of all classifications with filtering and export
- **Statistics Dashboard**: Visual analytics of classification trends and patterns

### Technical Features
- RESTful API with FastAPI backend
- Modern React frontend with TypeScript
- CSV-based database for lightweight data persistence
- Docker containerization for easy deployment
- Real-time classification results
- Export functionality for data analysis

## Technology Stack

### Backend
- **Framework**: FastAPI
- **ML Models**: 
  - BLIP (Image Captioning)
  - Toxic-BERT (Text Classification)
- **Libraries**: PyTorch, Transformers, Pandas
- **Runtime**: Python 3.10

### Frontend
- **Framework**: React with TypeScript
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **UI Components**: shadcn/ui
- **HTTP Client**: Fetch API

### Infrastructure
- **Containerization**: Docker & Docker Compose
- **Web Server**: Nginx (production)
- **API Server**: Uvicorn

## System Architecture
```
┌─────────────────┐
│   Web Browser   │
└────────┬────────┘
         │ HTTP
         ▼
┌─────────────────┐
│  React Frontend │ (Port 3000)
│   (Nginx)       │
└────────┬────────┘
         │ API Calls
         ▼
┌─────────────────┐
│  FastAPI Backend│ (Port 8000)
│   (Uvicorn)     │
└────────┬────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌────────┐ ┌──────────┐
│  BLIP  │ │Toxic-BERT│
│ Model  │ │  Model   │
└────────┘ └──────────┘
    │         │
    └────┬────┘
         ▼
    ┌──────────┐
    │CSV Database│
    └──────────┘
```

## Prerequisites

### Option 1: Docker (Recommended)
- Docker Desktop 20.10+
- Docker Compose 2.0+
- 8GB RAM minimum
- 10GB free disk space

### Option 2: Local Development
- Python 3.10+
- Node.js 18+
- CUDA-compatible GPU (optional, for faster inference)
- 8GB RAM minimum

## Installation & Setup

### Using Docker (Production)

1. Clone the repository:
```bash
git clone https://github.com/yourusername/toxic-content-classifier.git
cd toxic-content-classifier
```

2. Build and start the containers:
```bash
docker-compose up -d --build
```

3. Access the application:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/docs

### Local Development

#### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the backend server:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend/text-image-sense
```

2. Install dependencies:
```bash
npm install
```

3. Start development server:
```bash
npm run dev
```

4. Access at http://localhost:5173

## Usage

### Text Classification

1. Navigate to the Text Classification tab
2. Enter text in the input area
3. Click "Classify Text"
4. View results showing toxicity label, confidence score, and detailed breakdown

### Image Classification

1. Navigate to the Image Classification tab
2. Upload an image (JPG, PNG, BMP supported)
3. Click "Generate Caption & Classify"
4. View the generated caption and its toxicity classification

### Viewing History

1. Navigate to the History tab
2. Filter by input type (text/image) or classification label
3. Search through past classifications
4. Export data to CSV for analysis

## API Documentation

### Endpoints

#### POST /api/classify/text
Classify text for toxicity.

**Request Body:**
```json
{
  "text": "Your text here"
}
```

**Response:**
```json
{
  "label": "toxic",
  "confidence": 0.95,
  "non_toxic_score": 0.05,
  "toxic_score": 0.95,
  "timestamp": "2026-02-08 12:00:00",
  "input_type": "text"
}
```

#### POST /api/classify/image
Upload and classify an image.

**Request:** Multipart form data with image file

**Response:**
```json
{
  "caption": "Generated image caption",
  "label": "non-toxic",
  "confidence": 0.98,
  "non_toxic_score": 0.98,
  "toxic_score": 0.02,
  "timestamp": "2026-02-08 12:00:00",
  "input_type": "image"
}
```

#### GET /api/history
Retrieve classification history.

**Response:**
```json
[
  {
    "timestamp": "2026-02-08 12:00:00",
    "input_type": "text",
    "text": "Sample text",
    "label": "toxic",
    "confidence": 0.95,
    "non_toxic_score": 0.05,
    "toxic_score": 0.95
  }
]
```

#### GET /api/stats
Get classification statistics.

**Response:**
```json
{
  "total_records": 100,
  "text_inputs": 60,
  "image_inputs": 40,
  "toxic_count": 25,
  "non_toxic_count": 75
}
```

## Project Structure
```
toxic-content-classifier/
├── backend/
│   ├── classifier_pretrained.py    # Toxicity classification model
│   ├── imagecaption.py             # Image captioning model
│   ├── database.py                 # CSV database handler
│   ├── main.py                     # FastAPI application
│   ├── requirements.txt            # Python dependencies
│   ├── Dockerfile                  # Backend container config
│   └── toxicity_records.csv        # Classification database
├── frontend/
│   └── text-image-sense/
│       ├── src/
│       │   ├── components/         # React components
│       │   ├── pages/              # Page components
│       │   └── App.tsx             # Main app component
│       ├── Dockerfile              # Frontend container config
│       ├── nginx.conf              # Nginx configuration
│       └── package.json            # Node dependencies
├── docker-compose.yml              # Multi-container orchestration
└── README.md                       # This file
```

## Configuration

### Environment Variables

#### Backend
- `PYTHONUNBUFFERED=1`: Enable real-time logging

#### Frontend
- `VITE_API_URL`: Backend API URL (default: http://localhost:8000)

### Model Configuration

Models are automatically downloaded on first run. To use different models, modify:

**Image Captioning** (imagecaption.py):
```python
model_name = "Salesforce/blip-image-captioning-base"
```

**Text Classification** (classifier_pretrained.py):
```python
model_name = "unitary/toxic-bert"
```

## Performance Considerations

### Model Loading Time
- First startup: 2-5 minutes (model downloads)
- Subsequent startups: 10-30 seconds

### Inference Speed
- **With GPU**: 50-200ms per classification
- **Without GPU**: 500-2000ms per classification

### Resource Usage
- **RAM**: 4-8GB
- **Disk**: 2-3GB (models)
- **GPU VRAM**: 2-4GB (if using GPU)

## Troubleshooting

### Backend Issues

**Models not loading:**
```bash
# Pre-download models
cd backend
python -c "from classifier_pretrained import ToxicityClassifier; from imagecaption import ImageCaptioner; ToxicityClassifier(); ImageCaptioner()"
```

**Port already in use:**
```bash
# Change port in docker-compose.yml or stop conflicting service
docker-compose down
```

### Frontend Issues

**API connection failed:**
- Verify backend is running: http://localhost:8000/docs
- Check VITE_API_URL in .env matches backend URL
- Ensure CORS is enabled in backend

**Build errors:**
```bash
# Clear cache and rebuild
rm -rf node_modules package-lock.json
npm install
npm run build
```

### Docker Issues

**Container fails to start:**
```bash
# View logs
docker-compose logs backend
docker-compose logs frontend

# Rebuild containers
docker-compose down
docker-compose up -d --build
```

## Development

### Running Tests

Backend:
```bash
cd backend
pytest
```

Frontend:
```bash
cd frontend/text-image-sense
npm run test
```

### Code Style

Backend follows PEP 8 guidelines.
Frontend follows ESLint configuration.

## Deployment

### Production Deployment

1. Update environment variables for production
2. Configure reverse proxy (Nginx/Caddy)
3. Set up SSL certificates
4. Use production build:
```bash
docker-compose -f docker-compose.prod.yml up -d
```

### Cloud Deployment

Compatible with:
- AWS (EC2, ECS)
- Google Cloud Platform (Cloud Run, GKE)
- Azure (Container Instances, AKS)
- DigitalOcean (App Platform)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- BLIP model by Salesforce Research
- Toxic-BERT by Unitary
- FastAPI framework
- React and Vite communities

## Support

For issues, questions, or contributions, please open an issue on GitHub.

## Roadmap

- Multi-language support
- Batch processing capability
- User authentication system
- Advanced filtering options
- Model performance metrics
- A/B testing different models
- Real-time streaming classification