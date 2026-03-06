# 🚀 Crisis Classification Model - Quick Start

Get the AI model service running in **5 minutes**.

## ⚡ 5-Minute Setup

### 1. Install Dependencies
```bash
cd ai_model_service
pip install -r requirements.txt
```

First run downloads the model (~1.8GB from HuggingFace).

### 2. Run the Service
```bash
uvicorn inference:app --host 0.0.0.0 --port 8000
```

Output should show:
```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 3. Test the API
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Severe flooding in Bangladesh displaces thousands of people."
  }'
```

Expected response:
```json
{
  "label": "natural disaster",
  "confidence": 0.92,
  "all_scores": {...},
  "processing_time_ms": 245.67,
  "timestamp": "2026-03-06T12:34:56.789Z"
}
```

## 📊 What the Model Does

Classifies news articles into 6 crisis categories:

| Category | Example |
|----------|---------|
| **natural disaster** | Floods, earthquakes, storms, tsunamis |
| **food crisis** | Famine, food shortages, drought |
| **disease outbreak** | Pandemics, epidemics, health emergencies |
| **political unrest** | Protests, civil unrest, coups |
| **economic crisis** | Recession, unemployment, inflation |
| **conflict or war** | Armed conflict, wars, territorial disputes |

## 🛠️ Common Commands

### View API Documentation
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Check Service Health
```bash
curl http://localhost:8000/health
```

### Get Model Info
```bash
curl http://localhost:8000/info
```

### Run Tests
```bash
python test_classifier.py
```

## 🐳 Docker Deployment

### Build & Run
```bash
docker build -t crisis-classifier .
docker run --gpus all -p 8000:8000 crisis-classifier
```

### Or use Docker Compose
```bash
docker-compose up
```

## ⚙️ Configuration

### Use CPU Only
```bash
CUDA_VISIBLE_DEVICES="" uvicorn inference:app --host 0.0.0.0 --port 8000
```

### Multiple Workers (Production)
```bash
uvicorn inference:app --host 0.0.0.0 --port 8000 --workers 4
```

### With Gunicorn
```bash
gunicorn -w 4 -k uvicorn.workers.UvicornWorker inference:app --bind 0.0.0.0:8000
```

## 📈 Performance

| Device | Time/Request | Throughput |
|--------|--------------|-----------|
| GPU (A100) | 250ms | 4 req/s |
| GPU (T4) | 350ms | 3 req/s |
| CPU (8-core) | 2-3s | 0.5 req/s |

## 🔗 Integration

### Call from Python
```python
import requests

response = requests.post(
    "http://localhost:8000/predict",
    json={"text": "Your article text here"}
)
result = response.json()
print(result['label'], result['confidence'])
```

### Call from Main Backend
```python
# In backend/services/classification_service.py
response = requests.post(
    settings.CLASSIFICATION_ENDPOINT + "/predict",
    json={"text": article_text},
    timeout=30
)
```

## 🚢 Deploy to DigitalOcean Gradient AI

1. Push code to GitHub
2. Create new Gradient Deployment
3. Select GPU (A100 or T4)
4. Point to this Dockerfile
5. Expose port 8000

That's it! Your model will be live on Gradient AI.

## 📚 Next Steps

1. **Read** the full [README.md](README.md) for detailed docs
2. **Test** with `python test_classifier.py`
3. **Integrate** with your backend service
4. **Deploy** to DigitalOcean Gradient AI

## 🆘 Troubleshooting

**Q: Model download fails**
```bash
# Download manually
python -c "from transformers import pipeline; pipeline('zero-shot-classification', model='MoritzLaurer/deberta-v3-large-zeroshot-v2.0')"
```

**Q: GPU not detected**
```bash
python -c "import torch; print('GPU:', torch.cuda.is_available())"
```

**Q: Out of memory**
- Reduce number of workers
- Use CPU for testing
- Increase system swap

**Q: Port 8000 already in use**
```bash
uvicorn inference:app --host 0.0.0.0 --port 8001
```

## ✅ Verification Checklist

- [ ] Dependencies installed: `pip list | grep fastapi`
- [ ] Service running: `curl http://localhost:8000/health`
- [ ] Model loaded: `curl http://localhost:8000/info`
- [ ] Prediction works: `curl http://localhost:8000/predict` (with test data)
- [ ] Tests pass: `python test_classifier.py`
- [ ] API docs load: http://localhost:8000/docs

## 💡 Tips

1. **First run is slow** - Model downloads and loads (~2-5 min)
2. **GPU speeds it up 4-8x** - Invest in GPU access
3. **Batch requests together** - More efficient than single requests
4. **Monitor logs** - Check `logs/app.log` for errors
5. **Use health endpoint** - In monitoring/orchestration

---

**Ready to deploy?** See [DigitalOcean Gradient Docs](https://docs.digitalocean.com/products/app-platform/) for deployment steps.

Need help? Check the full [README.md](README.md)
