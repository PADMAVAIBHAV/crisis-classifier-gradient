# AI Global Knowledge Crisis Detector - Backend Architecture

## Project Overview

This is a production-ready backend for an AI-powered global crisis detection system. The system monitors global news sources, classifies crisis signals using deep learning models, detects anomalies, and generates AI-powered explanations and alerts.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                      FastAPI Application                        │
│                         (main.py)                               │
└───────────┬─────────────────────────────────────────────────────┘
            │
        ┌───┴─────────────────────────────────────────────────┐
        │              API Router (/api/v1)                   │
        └───┬─────────────────────────────────────────────────┘
            │
    ┌───────┴────────┬──────────────┬────────────┬─────────────┐
    │                │              │            │             │
┌───▼───┐    ┌──────▼────┐    ┌─────▼─┐   ┌────▼───┐   ┌─────▼──┐
│ /news │    │ /classify │    │/trends│   │/alerts │   │/analyze│
└───┬───┘    └──────┬────┘    └─────┬─┘   └────┬───┘   └────┬────┘
    │               │              │           │           │
    └─────────────┬─┴──────────────┴───────────┴───────────┘
                  │
        ┌─────────▼──────────────────────────────┐
        │      Backend Services Layer            │
        └──────────────────────────────────────────┘
        │
    ┌───┴────────┬──────────────┬──────────────┬────────────┐
    │            │              │              │            │
┌───▼────────────▼──┐ ┌────────▼────────┐ ┌───▼──────────┐ ┌──▼────────────┐
│ NewsService      │ │Classification   │ │Anomaly       │ │Explanation    │
│ ├─ fetch_news    │ │ ├─ classify_via │ │ ├─ detect    │ │├─ generate_    │
│ ├─ filter_       │ │ │   gradient_ai  │ │ │   anomalies│ │   explanation │
│ │  keywords      │ │ ├─ classify_    │ │ ├─ calc_     │ │├─ generate_    │
│ └─ get_region    │ │ │   local       │ │ │   trends   │ │   daily_report │
└───────────────────┘ ├─ batch_        │ │ └────────────┘ └────────────────┘
                      │   classify    │ │
                      │ ├─ _parse_     │ │
                      │   category    │ │
                      └────────────────┘ │
                                        │
                      ┌─────────────────┘
                      │
                    ┌─▼──────────────────┐
                    │ AlertService       │
                    │ ├─ generate_alert  │
                    │ ├─ batch_generate  │
                    │ ├─ filter_by_sev   │
                    │ └─ get_summary     │
                    └────────────────────┘
                      │
        ┌─────────────┴──────────────┐
        │                            │
   ┌────▼──────────┐       ┌────────▼─────┐
   │ DigitalOcean  │       │  Logging     │
   │ Gradient AI   │       │  Config     │
   │ Endpoints     │       │  Models     │
   └───────────────┘       └─────────────┘
```

## Directory Structure

```
ai-crisis-detector/
├── backend/                          # Main Python package
│   ├── __init__.py                  # Package initialization
│   ├── config.py                    # Configuration management
│   ├── logger.py                    # Logging setup
│   │
│   ├── models/                      # Data models
│   │   └── __init__.py             # Pydantic models for validation
│   │
│   ├── services/                    # Business logic layer
│   │   ├── __init__.py
│   │   ├── news_service.py         # News fetching and filtering
│   │   ├── classification_service.py # Crisis classification
│   │   ├── anomaly_service.py      # Trend and anomaly detection
│   │   ├── explanation_service.py  # AI explanations
│   │   └── alert_service.py        # Alert generation
│   │
│   └── api/                         # API routes
│       └── __init__.py             # FastAPI endpoints
│
├── main.py                          # FastAPI application entry point
├── requirements.txt                 # Python dependencies
├── .env.example                     # Example environment configuration
├── .gitignore                       # Git ignore rules
├── README.md                        # This file
└── logs/                            # Application logs (auto-created)
    ├── app.log                      # General application logs
    └── error.log                    # Error logs only
```

## Core Components

### 1. **NewsService** (`backend/services/news_service.py`)

**Purpose**: Fetches and filters global news articles from multiple sources.

**Key Features**:
- Fetches from NewsAPI with configurable search parameters
- Filters articles by crisis-related keywords
- Extracts geographic regions from article content
- Deduplicates articles by URL
- Returns structured NewsArticle objects

**Methods**:
- `fetch_news()`: Get latest news articles
- `filter_by_keywords()`: Filter crisis-related articles
- `get_region_from_article()`: Extract location information

### 2. **ClassificationService** (`backend/services/classification_service.py`)

**Purpose**: Classifies news articles into crisis categories using deep learning.

**Key Features**:
- Integrates with DigitalOcean Gradient AI inference endpoints
- Supports local keyword-based fallback classification
- Provides confidence scores for each classification
- Handles batch classification efficiently
- Supports 7 crisis categories:
  - Natural Disasters
  - Disease Outbreaks
  - Food Crisis
  - Political Unrest
  - Economic Crisis
  - Health Emergency
  - Conflict

**Methods**:
- `classify_article()`: Classify single article
- `batch_classify()`: Efficient batch classification
- `_classify_via_gradient_ai()`: Call Gradient AI endpoint
- `_classify_local()`: Fallback keyword-based classification

### 3. **AnomalyDetectionService** (`backend/services/anomaly_service.py`)

**Purpose**: Detects unusual spikes in crisis mention frequencies.

**Key Features**:
- Tracks crisis mention frequencies over time
- Detects anomalies using Isolation Forest algorithm
- Calculates Z-score anomalies
- Analyzes trends with growth rate calculation
- Identifies anomalies based on configurable thresholds

**Methods**:
- `detect_anomalies()`: Detect spikes in crisis signals
- `calculate_trends()`: Analyze crisis trends
- `detect_outliers_isolation_forest()`: ML-based outlier detection
- `calculate_zscore_anomalies()`: Statistical anomaly detection

### 4. **ExplanationService** (`backend/services/explanation_service.py`)

**Purpose**: Generates human-readable explanations for detected crises using LLMs.

**Key Features**:
- Integrates with DigitalOcean Gradient AI LLM endpoints
- Generates contextualized explanations for alerts
- Creates daily AI crisis intelligence reports
- Provides recommended response actions
- Fallback templates when LLM is unavailable

**Methods**:
- `generate_alert_explanation()`: Explain detected crisis
- `generate_daily_report()`: Generate daily summary
- `generate_recommended_actions()`: Suggest responses
- `_call_llm()`: Interface with Gradient AI LLM

### 5. **AlertService** (`backend/services/alert_service.py`)

**Purpose**: Generates structured crisis alerts and manages deduplication.

**Key Features**:
- Calculates risk scores using weighted factors
- Maps risk scores to severity levels (LOW, MEDIUM, HIGH, CRITICAL)
- Deduplicates alerts within configurable time windows
- Extracts location information from articles
- Provides alert filtering and summary statistics

**Risk Score Calculation**:
- Classification Confidence: 40%
- Mention Spike Magnitude: 30%
- Article Recency: 20%
- Regional Risk Factor: 10%

**Methods**:
- `generate_alert()`: Create single alert
- `batch_generate_alerts()`: Generate multiple alerts
- `filter_alerts_by_severity()`: Filter by risk level
- `get_alerts_summary()`: Generate summary statistics

## API Endpoints

### News Management
```
POST /api/v1/news
Query Parameters:
  - query: Custom search query (optional)
  - days_back: Days to search (1-30, default: 1)
  - language: Language code (default: en)
Response: List[NewsArticle]
```

### Crisis Classification
```
POST /api/v1/classify
Request Body: List[NewsArticle]
Response: List[ClassificationResult]
```

### Trend Analysis
```
GET /api/v1/trends
Query Parameters:
  - days_back: Days to analyze (1-90, default: 7)
Response: List[CrisisTrend]
```

### Crisis Alerts
```
GET /api/v1/alerts
Query Parameters:
  - min_severity: Minimum severity (low, medium, high, critical)
  - limit: Maximum results (1-100, default: 20)
Response: List[CrisisAlert]
```

### Real-time Analysis Pipeline
```
POST /api/v1/analyze
Request Body: NewsArticleRequest { text, title?, source? }
Response: AnalysisPipeline
```

This endpoint is crucial for hackathon demos showing the complete AI pipeline.

### Daily Report
```
GET /api/v1/report
Query Parameters:
  - date: Optional date (YYYY-MM-DD)
Response: ReportResponse
```

### Health Check
```
GET /api/v1/status
Response: Status information and configured services
```

## Configuration

Configuration is managed via environment variables in `.env` file:

```bash
# === NEWS API CONFIGURATION ===
NEWS_API_KEY=your_newsapi_key_here
GDELT_API_ENABLED=false
MAX_ARTICLES_PER_REQUEST=50

# === DIGITALOCEAN GRADIENT AI ===
GRADIENT_API_TOKEN=your_token_here
GRADIENT_WORKSPACE_ID=your_workspace_id_here
GRADIENT_BASE_URL=https://api.gradient.ai/v1
CLASSIFICATION_ENDPOINT=your_classification_endpoint_url
LLM_ENDPOINT=your_llm_endpoint_url

# === ANOMALY DETECTION ===
ANOMALY_THRESHOLD=2.5
WINDOW_SIZE=7

# === APP SETTINGS ===
DEBUG=True
LOG_LEVEL=INFO
RISK_SCORE_THRESHOLD=0.6
CONFIDENCE_THRESHOLD=0.7

# === CRISIS KEYWORDS ===
CRISIS_KEYWORDS=flood,drought,earthquake,outbreak,protest,inflation,food shortage,...
```

## Installation and Setup

### 1. **Create Virtual Environment**
```bash
cd /Users/VAIBHAV/Desktop/digitalOceam/ai-crisis-detector/ai-crisis-detector
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. **Install Dependencies**
```bash
pip install -r requirements.txt
```

### 3. **Configure Environment**
```bash
cp .env.example .env
# Edit .env with your API keys and configuration
```

### 4. **Run Application**
```bash
# Development mode with auto-reload
uvicorn main:app --reload

# Production mode
uvicorn main:app --host 0.0.0.0 --port 8000
```

### 5. **View API Documentation**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Data Models

### NewsArticle
Represents a news article from external sources.
```python
{
    "id": "article_id",
    "title": "Article headline",
    "content": "Full article text",
    "source": "BBC News",
    "url": "https://example.com/article",
    "published_at": "2024-03-06T10:00:00Z",
    "author": "John Doe"
}
```

### ClassificationResult
Result from crisis classification.
```python
{
    "category": "food_crisis",
    "confidence": 0.92,
    "scores": {
        "natural_disaster": 0.05,
        "food_crisis": 0.92,
        "political_unrest": 0.02
    },
    "processing_time_ms": 145.3
}
```

### CrisisAlert
Main alert object generated by the system.
```python
{
    "id": "alert_uuid",
    "crisis_type": "food_crisis",
    "location": {
        "region": "East Africa",
        "country": "Kenya"
    },
    "risk_level": "high",
    "risk_score": 0.85,
    "confidence": 0.92,
    "detected_at": "2024-03-06T10:30:00Z",
    "source_articles": [...],
    "ai_explanation": "Drought conditions are worsening...",
    "recommended_actions": [...]
}
```

### AnalysisPipeline
Complete execution record of the analysis pipeline (for demos).
```python
{
    "pipeline_id": "uuid",
    "article": {...},
    "steps": [
        {
            "step_name": "Article Ingestion",
            "status": "completed",
            "processing_time_ms": 2.5
        },
        {
            "step_name": "Gradient AI Classification",
            "status": "completed",
            "output_data": {...},
            "processing_time_ms": 145.3
        },
        ...
    ],
    "final_alert": {...},
    "total_processing_time_ms": 250.5,
    "completed_at": "2024-03-06T10:30:00Z"
}
```

## DigitalOcean Gradient AI Integration

The system is designed to leverage DigitalOcean Gradient AI for:

### 1. **Model Classification Endpoint**
- Host HuggingFace transformer models
- Classification model: `distilbert-base-uncased-finetuned-sst-2-english` (or custom fine-tuned)
- Endpoint: Configure `CLASSIFICATION_ENDPOINT` in `.env`

### 2. **LLM for Explanation Generation**
- Host open-source LLM: `mistral-7b`
- Used for generating human-readable explanations
- Endpoint: Configure `LLM_ENDPOINT` in .env`

### Implementation Steps:
1. Deploy classification model to Gradient AI
2. Deploy LLM to Gradient AI
3. Update `.env` with endpoint URLs and API tokens
4. Services automatically call endpoints

## Development Roadmap

### Step 1: Backend Setup ✅ (COMPLETE)
- [x] Project structure
- [x] Configuration management
- [x] Data models
- [x] News service
- [x] Classification service
- [x] Anomaly detection
- [x] Explanation service
- [x] Alert generation
- [x] FastAPI application
- [x] API endpoints

### Step 2: Database Integration (PLANNED)
- [ ] PostgreSQL schema for articles, alerts, trends
- [ ] SQLAlchemy ORM models
- [ ] Database migrations
- [ ] Data persistence layer

### Step 3: Frontend Dashboard (PLANNED)
- [ ] React + Vite setup
- [ ] Crisis alerts panel
- [ ] Global crisis map (React Leaflet)
- [ ] Trend charts (Recharts)
- [ ] Live analysis tool
- [ ] AI pipeline visualization

### Step 4: Deployment (PLANNED)
- [ ] Docker containerization
- [ ] DigitalOcean App Platform setup
- [ ] Database hosting
- [ ] CI/CD pipeline
- [ ] Monitoring and logging

## Logging

Application logs are stored in `logs/` directory:
- `logs/app.log`: All application events
- `logs/error.log`: Errors only

Log level can be configured via `LOG_LEVEL` environment variable.

## Performance Considerations

- **Batch Classification**: Use `batch_classify()` for processing multiple articles
- **Caching**: Configuration is cached using `@lru_cache`
- **Async API**: FastAPI handles concurrent requests efficiently
- **Deduplication**: Alerts are deduplicated within 6-hour windows

## Security Notes

For production deployment:
1. Set `DEBUG=False`
2. Use environment variables for API keys (never commit to git)
3. Configure CORS origins specifically
4. Implement authentication on API endpoints
5. Use HTTPS for all connections
6. Rate limit API endpoints

## Next Steps

1. Deploy classification model to DigitalOcean Gradient AI
2. Deploy LLM to DigitalOcean Gradient AI
3. Configure API endpoints in `.env`
4. Test API endpoints with sample data
5. Build React frontend dashboard
6. Deploy to DigitalOcean App Platform

## Support and Documentation

- API Docs: http://localhost:8000/docs
- GitHub: [project repository]
- Issue Tracker: [GitHub issues]

---

**Version**: 1.0.0  
**Last Updated**: March 2024  
**Status**: Production Ready for Backend, Frontend TBD
