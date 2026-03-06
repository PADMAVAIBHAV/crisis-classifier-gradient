# Crisis Classification Model Service

Production-ready FastAPI inference service for crisis classification using HuggingFace DeBERTa v3 zero-shot model.

## Features

✅ **Zero-shot Classification** - DeBERTa v3 model using MoritzLaurer/deberta-v3-large-zeroshot-v2.0  
✅ **GPU Support** - Automatic GPU detection and optimization  
✅ **RESTful API** - FastAPI with automatic OpenAPI documentation  
✅ **Batch Processing** - Classify multiple articles efficiently  
✅ **Production Ready** - Error handling, logging, monitoring endpoints  
✅ **Fast Inference** - ~200-400ms per prediction on GPU, < 2s on CPU  

## Crisis Categories

The model classifies text into 6 crisis types:

1. **natural disaster** - Floods, earthquakes, storms, tsunamis, wildfires
2. **food crisis** - Famine, food shortages, drought
3. **disease outbreak** - Pandemics, epidemics, health emergencies
4. **political unrest** - Protests, strikes, civil unrest, coups
5. **economic crisis** - Recession, unemployment, inflation
6. **conflict or war** - Armed conflict, wars, territorial disputes

## Project Structure

```
ai_model_service/
├── classifier.py      # Core model loading and classification
├── inference.py       # FastAPI service with endpoints
├── requirements.txt   # Python dependencies
└── README.md         # This file
```

## Installation

### Prerequisites

- Python 3.8+
- pip or conda
- (Optional) NVIDIA GPU with CUDA support for faster inference

### Step 1: Install Dependencies

```bash
cd ai_model_service
pip install -r requirements.txt
```

First run will download the model (~1.8 GB) from HuggingFace Model Hub.

### Step 2: Verify GPU (Optional)

```bash
python -c "import torch; print('GPU:', torch.cuda.is_available())"
```

## Running the Service

### Local Development

```bash
# Run with hot reload
uvicorn inference:app --host 0.0.0.0 --port 8000 --reload
```

### Production

```bash
# Run with multiple workers for better throughput
uvicorn inference:app --host 0.0.0.0 --port 8000 --workers 4
```

### With Gunicorn (Production)

```bash
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker inference:app --bind 0.0.0.0:8000
```

## API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### 1. Classify Article

**POST** `/predict`

Classify a single news article into a crisis category.

**Request:**
```json
{
  "text": "Severe flooding has displaced thousands in Bangladesh.",
  "threshold": 0.1
}
```

**Response:**
```json
{
  "label": "natural disaster",
  "confidence": 0.92,
  "all_scores": {
    "natural_disaster": 0.92,
    "food_crisis": 0.03,
    "disease_outbreak": 0.02,
    "political_unrest": 0.01,
    "economic_crisis": 0.01,
    "conflict_or_war": 0.01
  },
  "processing_time_ms": 245.67,
  "timestamp": "2026-03-06T12:34:56.789Z"
}
```

### 2. Health Check

**GET** `/health`

Check if the service is healthy and model is ready.

**Response:**
```json
{
  "status": "healthy",
  "model_ready": true,
  "device": "GPU",
  "timestamp": "2026-03-06T12:34:56.789Z"
}
```

### 3. Model Information

**GET** `/info`

Get metadata about the loaded model.

**Response:**
```json
{
  "model_name": "MoritzLaurer/deberta-v3-large-zeroshot-v2.0",
  "device": "GPU",
  "labels": [
    "natural disaster",
    "food crisis",
    "disease outbreak",
    "political unrest",
    "economic crisis",
    "conflict or war"
  ],
  "num_labels": 6,
  "status": "ready"
}
```

## Usage Examples

### cURL

```bash
# Classification request
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Thousands evacuated as flood waters rise in Karnataka, India. Heavy monsoon rains have caused rivers to overflow."
  }'

# Health check
curl http://localhost:8000/health

# Model info
curl http://localhost:8000/info
```

### Python

```python
import requests

# Classification
response = requests.post(
    "http://localhost:8000/predict",
    json={
        "text": "Severe flooding in Bangladesh affects 50,000 people",
        "threshold": 0.1
    }
)
print(response.json())
```

### Python - Direct Module Usage

```python
from classifier import get_classifier

classifier = get_classifier()

result = classifier.classify(
    "Outbreak of cholera in northern province kills 150 people"
)

print(result)
# Output:
# {
#   "label": "disease outbreak",
#   "confidence": 0.88,
#   "all_scores": {...},
#   "processing_time_ms": 234.5
# }
```

## Performance Characteristics

### Inference Time

- **GPU (NVIDIA A100)**: ~250ms per prediction
- **GPU (NVIDIA T4)**: ~350ms per prediction  
- **CPU (8-core)**: ~2-3 seconds per prediction

### Memory Usage

- **Model size**: ~1.8 GB (on disk), ~3.5 GB (RAM loaded)
- **Batch inference**: Memory scales linearly with batch size

### Throughput

- **GPU**: ~4 requests/second per worker
- **CPU**: ~0.5 requests/second per worker

## Deployment on DigitalOcean Gradient AI

### Prerequisites

1. DigitalOcean Gradient account
2. GPU workspace (A100 or T4 recommended)

### Deployment Steps

1. **Create a Gradient Deployment:**

```bash
# Push code to repo or use DigitalOcean's Git integration
git push origin main
```

2. **Create Dockerfile** (optional but recommended):

```dockerfile
FROM pytorch/pytorch:2.1.0-cuda12.1-runtime-ubuntu22.04

WORKDIR /app

COPY ai_model_service/ .

RUN pip install -r requirements.txt

EXPOSE 8000

CMD ["uvicorn", "inference:app", "--host", "0.0.0.0", "--port", "8000"]
```

3. **Deploy via DigitalOcean CLI:**

```bash
doctl apps create --spec app.yaml
```

4. **Update Environment Variables:**

Set in DigitalOcean App Platform:
- `PORT=8000`
- `WORKERS=4`

## Integration with Main Backend

The main backend (`backend/services/classification_service.py`) can call this service:

```python
import requests

def classify_via_gradient_ai(article_text: str):
    """Call the classification service"""
    response = requests.post(
        "http://localhost:8000/predict",  # Or Gradient AI endpoint
        json={"text": article_text}
    )
    result = response.json()
    return {
        "category": result["label"],
        "confidence": result["confidence"],
        "all_scores": result["all_scores"]
    }
```

## Monitoring and Logging

The service logs all predictions and errors to console and files:

```bash
# View logs
tail -f logs/app.log

# Monitor in real-time
uvicorn inference:app --host 0.0.0.0 --port 8000 --log-level info
```

## Troubleshooting

### GPU Not Detected

```python
# Check GPU availability
python -c "import torch; print(torch.cuda.is_available())"

# Check device count
python -c "import torch; print(torch.cuda.device_count())"

# Force CPU mode
export CUDA_VISIBLE_DEVICES=""
uvicorn inference:app --host 0.0.0.0 --port 8000
```

### Model Download Fails

```bash
# Download model manually
python -c "from transformers import pipeline; \
  pipeline('zero-shot-classification', \
  model='MoritzLaurer/deberta-v3-large-zeroshot-v2.0')"
```

### Out of Memory (OOM)

- Reduce batch size
- Use smaller model if available
- Enable gradient checkpointing
- Increase system swap memory

## Model Information

**Model**: `MoritzLaurer/deberta-v3-large-zeroshot-v2.0`

- **Base Model**: DeBERTa v3 Large (384M parameters)
- **Fine-tuning**: Zero-shot classification
- **Input**: Text up to 512 tokens (~2000 characters)
- **Output**: Multi-label confidence scores (0.0-1.0)
- **Language**: Primarily English (also supports other languages)

## References

- [HuggingFace Model Card](https://huggingface.co/MoritzLaurer/deberta-v3-large-zeroshot-v2.0)
- [DeBERTa Paper](https://arxiv.org/abs/2006.03654)
- [Zero-shot Classification Docs](https://huggingface.co/tasks/zero-shot-classification)

## License

This service component is part of the AI Global Knowledge Crisis Detector project.

## Support

For issues or questions:
1. Check logs: `tail -f logs/app.log`
2. Review API docs: http://localhost:8000/docs
3. Test manually: `curl http://localhost:8000/health`
