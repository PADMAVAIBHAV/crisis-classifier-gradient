# Quick Start Guide - Backend Setup

## What You Have

✅ **Python 3.13.11** - Exceeds requirement of 3.10+  
✅ **Complete Backend Architecture** - Production-ready code structure  
✅ **All Core Services** - News, Classification, Anomaly Detection, Explanation, Alerts  
✅ **FastAPI Application** - With 7 complete REST API endpoints  
✅ **Comprehensive Documentation** - Architecture guide and README  

---

## 5-Minute Startup

### 1. Navigate to Project Directory
```bash
cd /Users/VAIBHAV/Desktop/digitalOceam/ai-crisis-detector/ai-crisis-detector
```

### 2. Activate Virtual Environment
```bash
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```
*(You already have transformers installed)*

### 4. Set Up Configuration
```bash
cp .env.example .env
# Edit .env with your API keys (create accounts first)
```

### 5. Run the Application
```bash
uvicorn main:app --reload
```

### 6. View API Documentation
Open browser to: **http://localhost:8000/docs**

---

## API Keys Required

Before you can test the system fully, you need:

### 1. **NewsAPI Key** (for news fetching)
- Go to: https://newsapi.org
- Sign up for free account
- Get your API key
- Add to `.env`: `NEWS_API_KEY=your_key_here`

### 2. **DigitalOcean Gradient AI Credentials** (for model inference)
- Sign up at: https://www.digitalocean.com/products/ai-platform
- Create workspace
- Deploy models (important for hackathon!)
- Get API token and endpoint URLs
- Add to `.env`:
  ```
  GRADIENT_API_TOKEN=your_token
  GRADIENT_WORKSPACE_ID=your_workspace_id
  CLASSIFICATION_ENDPOINT=your_endpoint_url
  LLM_ENDPOINT=your_llm_endpoint_url
  ```

---

## Complete File Structure

```
ai-crisis-detector/
├── backend/
│   ├── __init__.py              ← Package init
│   ├── config.py                ← Configuration management
│   ├── logger.py                ← Logging setup
│   │
│   ├── models/
│   │   └── __init__.py          ← Pydantic data models (NewsArticle, CrisisAlert, etc.)
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── news_service.py      ← News fetching & filtering
│   │   ├── classification_service.py    ← Article classification
│   │   ├── anomaly_service.py   ← Trend & anomaly detection
│   │   ├── explanation_service.py       ← AI explanations
│   │   └── alert_service.py     ← Alert generation
│   │
│   └── api/
│       └── __init__.py          ← FastAPI routes (7 endpoints)
│
├── main.py                      ← FastAPI application entry point
├── requirements.txt             ← Python dependencies
├── .env.example                 ← Configuration template
├── .gitignore                   ← Git ignore rules
├── README.md                    ← Project documentation
├── ARCHITECTURE.md              ← Detailed architecture guide
├── QUICKSTART.md                ← This file
├── logs/                        ← Application logs (auto-created)
└── venv/                        ← Virtual environment
```

---

## Testing the API

### Using Swagger UI (Browser)
1. Start the app: `uvicorn main:app --reload`
2. Open: http://localhost:8000/docs
3. Try endpoints interactively

### Using curl

#### Health Check
```bash
curl http://localhost:8000/api/v1/status
```

#### Fetch News
```bash
curl "http://localhost:8000/api/v1/news?days_back=1"
```

#### Classify Articles
```bash
curl -X POST http://localhost:8000/api/v1/classify \
  -H "Content-Type: application/json" \
  -d '[
    {
      "title": "Severe drought affecting East Africa",
      "content": "Multiple countries report severe drought conditions...",
      "source": "BBC News",
      "url": "http://example.com/article",
      "published_at": "2024-03-06T10:00:00Z"
    }
  ]'
```

#### Real-Time Pipeline Analysis (Hackathon Demo!)
```bash
curl -X POST http://localhost:8000/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Severe drought affecting East Africa crop production...",
    "title": "Food crisis developing",
    "source": "News Source"
  }'
```

---

## Module Overview

### Core Services

#### 🔴 `NewsService`
- Fetches articles from NewsAPI
- Filters by crisis keywords (flood, drought, outbreak, etc.)
- Extracts geographic regions
- Returns structured NewsArticle objects

#### 🟡 `ClassificationService`
- Sends articles to Gradient AI for classification
- 7 crisis categories: Natural Disasters, Disease, Food, Political, Economic, Health, Conflict
- Provides confidence scores
- Falls back to local keyword matching if API unavailable

#### 🟢 `AnomalyDetectionService`
- Detects unusual spikes in crisis mentions
- Uses Isolation Forest + statistical methods
- Calculates growth rates and trends
- Configurable threshold (default: 2.5x spike)

#### 🔵 `ExplanationService`
- Calls Gradient AI LLM endpoints
- Generates human-readable explanations
- Creates daily crisis intelligence reports
- Suggests recommended actions
- Has fallback templates

#### 🟣 `AlertService`
- Combines all signals into structured alerts
- Calculates risk scores (40% confidence + 30% spike + 20% recency + 10% regional)
- Deduplicates alerts (6-hour window)
- Outputs CrisisAlert objects

---

## Key Endpoint for Hackathon: `/api/v1/analyze`

This endpoint shows the complete AI pipeline in action:

```
Input: Custom news article
  ↓
Step 1: Article Ingestion (parse text)
  ↓
Step 2: Gradient AI Classification (category + confidence)
  ↓
Step 3: Trend Analysis (check for anomalies)
  ↓
Step 4: LLM Explanation Generation (understand why)
  ↓
Step 5: Alert Generation (create alert)
  ↓
Output: AnalysisPipeline showing all steps
```

**This demonstrates:**
- Gradient AI integration
- ML inference
- AI reasoning
- Real-time processing
- Transparent step-by-step explanation

**Perfect for impressing hackathon judges!**

---

## Configuration Explained

### `NEWS_API_KEY`
- Get from: https://newsapi.org
- Allows fetching 100+ articles per request
- Free tier: 100 requests/day

### `CLASSIFICATION_ENDPOINT`
- URL to your Gradient AI deployed model
- Format: `https://api.gradient.ai/v1/models/{model_id}/predict`
- Requires Gradient AI account setup

### `LLM_ENDPOINT`
- URL to your Gradient AI deployed LLM
- Format: `https://api.gradient.ai/v1/chat/completions`
- Model: mistral-7b or similar

### `ANOMALY_THRESHOLD`
- Default: 2.5 (means 2.5x spike triggers alert)
- Adjust based on sensitivity preference
- Higher = fewer false positives

### `WINDOW_SIZE`
- Default: 7 days
- Use for trend analysis baseline
- Compare current vs. previous period

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'fastapi'"
```bash
# Activate venv and install dependencies
source venv/bin/activate
pip install -r requirements.txt
```

### "Connection refused" when calling Gradient AI
- Check `CLASSIFICATION_ENDPOINT` and `LLM_ENDPOINT` in `.env`
- Verify endpoints are correct URLs
- Ensure `GRADIENT_API_TOKEN` is valid

### No API output (empty responses)
- APIs return empty if services not configured
- Check `.env` file has API keys
- Check logs in `logs/app.log`

### "Port 8000 already in use"
```bash
# Use different port
uvicorn main:app --reload --port 8001
```

---

## Next Steps

### 1. **Deploy Models to Gradient AI** (CRITICAL)
This is what makes your hackathon entry impressive!
- Create Gradient AI workspace
- Deploy HuggingFace model for classification
- Deploy LLM (mistral-7b) for explanations
- Get endpoint URLs and add to `.env`

### 2. **Test Complete Pipeline**
- Set up NewsAPI account
- Populate `.env` file
- Run `/api/v1/analyze` endpoint
- See all 5 steps execute in real-time

### 3. **Build Frontend Dashboard** (Step 2)
- React + Vite
- Display crisis alerts
- Show global map
- Visualize trends
- Integrate with backend API

### 4. **Deploy Everything** (Step 3)
- DigitalOcean App Platform
- Database (PostgreSQL)
- CI/CD pipeline
- Monitoring

---

## Code Quality

- ✅ Clean, modular architecture
- ✅ Comprehensive docstrings
- ✅ Type hints throughout
- ✅ Error handling
- ✅ Logging support
- ✅ Configuration management
- ✅ Fallback strategies

---

## Performance

- Batch classification for multiple articles
- Cached configuration loading
- Alert deduplication to prevent duplicates
- Async-ready FastAPI application
- Optional database caching (future)

---

## For Hackathon Judges

Key features to demonstrate:

1. **AI Pipeline Integration** ← Backend
   - News collection
   - ML classification
   - Anomaly detection
   - LLM reasoning
   - Structured alerts

2. **Gradient AI Usage** ← KEY FEATURE
   - Classification endpoint
   - LLM endpoint
   - GPU-accelerated inference

3. **Production Quality**
   - Modular code
   - Error handling
   - Logging
   - Documentation

4. **Real-Time Analysis**
   - `/api/v1/analyze` endpoint
   - Step-by-step pipeline visualization
   - Full AI reasoning transparent

---

## Files You Have Now

| File | Purpose | Status |
|------|---------|--------|
| `main.py` | FastAPI entry point | ✅ Ready |
| `backend/config.py` | Configuration | ✅ Ready |
| `backend/logger.py` | Logging setup | ✅ Ready |
| `backend/models/__init__.py` | Data models | ✅ Ready |
| `backend/services/news_service.py` | News fetching | ✅ Ready |
| `backend/services/classification_service.py` | ML classification | ✅ Ready |
| `backend/services/anomaly_service.py` | Trend detection | ✅ Ready |
| `backend/services/explanation_service.py` | AI explanation | ✅ Ready |
| `backend/services/alert_service.py` | Alert generation | ✅ Ready |
| `backend/api/__init__.py` | API endpoints | ✅ Ready |
| `requirements.txt` | Dependencies | ✅ Ready |
| `README.md` | Documentation | ✅ Ready |
| `ARCHITECTURE.md` | Detailed architecture | ✅ Ready |
| `.env.example` | Configuration template | ✅ Ready |
| `.gitignore` | Git config | ✅ Ready |

---

## Command Cheat Sheet

```bash
# Activate environment
source venv/bin/activate

# Install packages
pip install -r requirements.txt

# Run development server
uvicorn main:app --reload

# Run production server
uvicorn main:app --host 0.0.0.0 --port 8000

# View API docs
# Browser: http://localhost:8000/docs

# Test API with curl
curl http://localhost:8000/api/v1/status

# View logs
tail -f logs/app.log
```

---

**Status**: ✅ STEP 1 COMPLETE - Backend Ready  
**Next**: Deploy to Gradient AI + Build Frontend  
**Timeline**: Backend fully functional, 2-3 days to Gradient AI setup, 3-5 days for frontend

---

Happy coding! 🚀

