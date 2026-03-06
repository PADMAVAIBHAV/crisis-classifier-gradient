# Backend Architecture Guide

## Complete Backend Structure

### Project: AI Global Knowledge Crisis Detector
**Purpose**: Production-ready backend for AI-powered global crisis detection system

---

## Level 1: Application Layer

### `main.py` - FastAPI Application Entry Point
**Responsibility**: Initialize and configure the FastAPI application

**Key Components**:
- **Startup Events**: Initialize services and log startup information
- **Shutdown Events**: Cleanup on graceful shutdown
- **CORS Middleware**: Allow cross-origin requests from React frontend
- **Root Route**: API documentation and endpoint listing
- **Exception Handlers**: Global error handling

**Key Functions**:
- `app.include_router(api_router)`: Register all API routes
- `@app.on_event("startup")`: Startup initialization
- `@app.on_event("shutdown")`: Shutdown cleanup

**Dependencies**:
- FastAPI
- Middleware classes
- Routes from `backend.api`

---

## Level 2: API Layer (`backend/api/__init__.py`)

### API Router - FastAPI Route Definition
**Responsibility**: Define all REST API endpoints and their implementations

### Endpoints Overview

#### 1. News Management
```
POST /api/v1/news
Purpose: Fetch and filter global news articles
Parameters:
  - query: Custom search query
  - days_back: Historical search window
  - language: Language filter
Returns: List of NewsArticle objects
```

#### 2. Classification
```
POST /api/v1/classify
Purpose: Classify articles into crisis categories
Request: List of articles
Response: Classification results with confidence scores
Uses: Gradient AI inference endpoints
```

#### 3. Trend Analysis
```
GET /api/v1/trends
Purpose: Analyze crisis trends over time
Returns: Crisis trends with growth rates
```

#### 4. Alerts
```
GET /api/v1/alerts
Purpose: Retrieve current crisis alerts
Filters: Min severity, limit
Returns: List of active alerts
```

#### 5. **Real-time Pipeline Analysis** (Important for Hackathon)
```
POST /api/v1/analyze
Purpose: Demonstrate complete AI pipeline in real-time
Request: Custom news article text
Response: AnalysisPipeline showing:
  1. Article Ingestion
  2. Gradient AI Classification
  3. Trend Analysis
  4. LLM Explanation Generation
  5. Alert Generation

This endpoint is crucial for showing judges the complete
AI processing pipeline step-by-step.
```

#### 6. Daily Report
```
GET /api/v1/report
Purpose: Generate AI-powered daily crisis intelligence report
Returns: Comprehensive summary of global crisis signals
```

#### 7. Health Check
```
GET /api/v1/status
Purpose: Service health and configuration status
Returns: Status of all integrated services
```

---

## Level 3: Business Logic Layer (`backend/services/`)

### ServiceArchitecture

Each service is responsible for a specific aspect of the crisis detection pipeline:

```
┌──────────────────────────────────────────────┐
│         News Data Collection Service          │
│  ├─ Fetch from NewsAPI                       │
│  ├─ Filter by crisis keywords                │
│  ├─ Extract geographic regions               │
│  └─ Return structured data                   │
└──────────────────┬───────────────────────────┘
                   │
┌──────────────────▼───────────────────────────┐
│      Crisis Classification Service            │
│  ├─ Call Gradient AI endpoint                │
│  ├─ Classify articles into categories        │
│  ├─ Provide confidence scores                │
│  ├─ Fallback local keyword matching          │
│  └─ Batch processing support                 │
└──────────────────┬───────────────────────────┘
                   │
┌──────────────────▼───────────────────────────┐
│    Anomaly Detection Service                  │
│  ├─ Track mention frequencies                │
│  ├─ Detect unusual spikes                    │
│  ├─ Calculate trends                         │
│  ├─ Use Isolation Forest algorithm           │
│  └─ Statistical analysis                     │
└──────────────────┬───────────────────────────┘
                   │
┌──────────────────▼───────────────────────────┐
│    AI Explanation Service                     │
│  ├─ Call Gradient AI LLM endpoint            │
│  ├─ Generate alert explanations              │
│  ├─ Create daily reports                     │
│  ├─ Suggest recommended actions              │
│  └─ Fallback templated explanations          │
└──────────────────┬───────────────────────────┘
                   │
┌──────────────────▼───────────────────────────┐
│       Alert Generation Service                │
│  ├─ Calculate risk scores                    │
│  ├─ Create structured alerts                 │
│  ├─ Deduplicate alerts                       │
│  ├─ Generate alert summaries                 │
│  └─ Filter by severity                       │
└──────────────────────────────────────────────┘
```

### Service Responsibilities

#### `news_service.py` - News Collection and Filtering

**Purpose**: Fetch global news articles and identify crisis-related content

**Key Methods**:
- `fetch_news(query, days_back, language)`: Main news collection
- `_fetch_from_newsapi(...)`: NewsAPI integration
- `filter_by_keywords(articles)`: Filter crisis-related articles
- `get_region_from_article(article)`: Extract geographic location

**External Dependencies**:
- NewsAPI.org endpoint (configured via `NEWS_API_KEY`)
- GDELT (optional, configured via `GDELT_API_ENABLED`)

**Output Format**:
```python
List[NewsArticle] with:
  - title: Article headline
  - content: Article body
  - source: News source name
  - url: Article URL
  - published_at: Publication timestamp
  - author: Article author
  - image_url: Featured image
```

---

#### `classification_service.py` - Crisis Classification

**Purpose**: Classify articles into crisis categories using AI models

**Key Methods**:
- `classify_article(article)`: Classify single article
- `batch_classify(articles)`: Efficient batch classification
- `_classify_via_gradient_ai(article)`: Call Gradient AI inference
- `_classify_local(article)`: Fallback keyword-based classification

**Crisis Categories**:
1. `NATURAL_DISASTER` - Floods, earthquakes, wildfires, hurricanes
2. `DISEASE_OUTBREAK` - Pandemics, epidemics, health emergencies
3. `FOOD_CRISIS` - Famine, drought, food shortages
4. `POLITICAL_UNREST` - Protests, strikes, coup, civil unrest
5. `ECONOMIC_CRISIS` - Recession, inflation, unemployment
6. `HEALTH_EMERGENCY` - Medical crises, hospital emergencies
7. `CONFLICT` - War, armed conflict, territorial disputes

**DigitalOcean Integration**:
- Sends articles to `CLASSIFICATION_ENDPOINT`
- Uses model: `CLASSIFICATION_MODEL` (default: distilbert)
- Requires: `GRADIENT_API_TOKEN` and `GRADIENT_WORKSPACE_ID`

**Output Format**:
```python
ClassificationResult with:
  - category: CrisisCategory enum
  - confidence: float (0.0-1.0)
  - scores: Dict of all category scores
  - processing_time_ms: float
```

---

#### `anomaly_service.py` - Trend and Anomaly Detection

**Purpose**: Detect unusual spikes in crisis mention frequencies that signal escalating situations

**Key Methods**:
- `detect_anomalies(crisis_data)`: Find anomalous spikes
- `calculate_trends(crisis_data)`: Analyze trends with growth rates
- `detect_outliers_isolation_forest(data)`: ML-based outlier detection
- `calculate_zscore_anomalies(values, threshold)`: Statistical analysis

**Anomaly Detection Methods**:
1. **Isolation Forest**: Unsupervised outlier detection
2. **Z-Score**: Statistical deviation analysis
3. **Spike Detection**: Compare current vs. baseline mention counts

**Configuration**:
- `ANOMALY_THRESHOLD`: Spike magnitude threshold (default: 2.5x)
- `WINDOW_SIZE`: Rolling window size in days (default: 7)

**Output Format**:
```python
List[AnomalyAlert] with:
  - detected_at: datetime
  - metric: str (e.g., "food_crisis_mention_spike")
  - baseline: float
  - current_value: float
  - spike_magnitude: float
  - affected_categories: List[CrisisCategory]
```

---

#### `explanation_service.py` - AI-Powered Explanations

**Purpose**: Generate human-readable explanations for detected crises using LLMs

**Key Methods**:
- `generate_alert_explanation(alert)`: Explain detected crisis
- `generate_daily_report(...)`: Create daily intelligence report
- `generate_recommended_actions(alert)`: Suggest response actions
- `_call_llm(prompt)`: Interface with Gradient AI LLM

**LLM Integration**:
- Endpoint: `LLM_ENDPOINT`
- Model: `LLM_MODEL` (default: mistral-7b)
- Requires: `GRADIENT_API_TOKEN`

**Prompt Templates**:
1. **Alert Explanation**: Why crisis detected, contributing factors
2. **Daily Report**: Global crisis summary, regional impacts
3. **Recommended Actions**: Context-specific response suggestions

**Features**:
- Fallback templated explanations if LLM unavailable
- Context-aware recommendations based on crisis type
- Professional, structured output

**Output**: Human-readable strings explaining:
- Crisis detection reasoning
- Underlying causes
- Affected populations
- Recommended responses

---

#### `alert_service.py` - Alert Generation and Management

**Purpose**: Generate structured crisis alerts and prevent duplicate alerts

**Key Methods**:
- `generate_alert(articles, classification, spike)`: Create single alert
- `batch_generate_alerts(...)`: Efficiently create multiple alerts
- `filter_alerts_by_severity(alerts, min_level)`: Filter by risk level
- `get_alerts_summary(alerts)`: Generate statistics

**Risk Score Calculation** (weighted formula):
```
Risk Score = (0.4 × Classification Confidence) +
             (0.3 × Mention Spike Magnitude) +
             (0.2 × Article Recency) +
             (0.1 × Regional Risk Factor)
```

**Risk Levels**:
- `CRITICAL`: Risk score ≥ 0.8
- `HIGH`: Risk score 0.6-0.8
- `MEDIUM`: Risk score 0.4-0.6
- `LOW`: Risk score < 0.4

**Deduplication**:
- 6-hour deduplication window per category+region combination
- Prevents alert storms for the same situation

**Output Format**:
```python
CrisisAlert with:
  - id: UUID
  - crisis_type: CrisisCategory
  - location: CrisisLocation (region, country)
  - risk_level: RiskLevel enum
  - risk_score: float (0-1)
  - confidence: float (0-1)
  - detected_at: datetime
  - source_articles: List[NewsArticle]
  - ai_explanation: str (from LLM)
  - recommended_actions: List[str]
```

---

## Level 4: Configuration and Utilities

### `backend/config.py` - Configuration Management

**Purpose**: Centralized configuration from environment variables

**Key Features**:
- **Pydantic Settings**: Type-safe configuration
- **Environment Variables**: Load from `.env` file
- **Cached Access**: `@lru_cache` for performance
- **Default Values**: Sensible defaults for all settings

**Configuration Categories**:
1. **News API**: NewsAPI key, GDELT settings
2. **Gradient AI**: API token, workspace ID, endpoints
3. **Models**: Classification and LLM model names
4. **Anomaly Detection**: Thresholds and window sizes
5. **Application**: Debug mode, logging level
6. **Risk Scoring**: Risk thresholds and confidence minimums
7. **Crisis Keywords**: Keywords that trigger classification

**Usage**:
```python
from backend.config import settings
api_key = settings.NEWS_API_KEY
threshold = settings.ANOMALY_THRESHOLD
keywords = settings.keywords_list  # Parsed list
```

---

### `backend/logger.py` - Application Logging

**Purpose**: Configure structured logging for debugging and monitoring

**Features**:
- **Dual Output**: Console and file logging
- **Rotation**: Automatic log file rotation (10MB each)
- **Severity Levels**: Separate files for all logs and errors only
- **Timestamps**: All log entries timestamped

**Log Files**:
- `logs/app.log`: All application events (DEBUG and above)
- `logs/error.log`: Errors only (ERROR and CRITICAL)

**Configuration**:
- Log level via `LOG_LEVEL` environment variable
- Formatter includes timestamp, logger name, level, and message

**Usage**:
```python
# Get logger for specific module
logger = logging.getLogger(__name__)
logger.info("Information message")
logger.error("Error message")
```

---

## Level 5: Data Models (`backend/models/__init__.py`)

### Pydantic Data Models

**Purpose**: Type validation, serialization, and API documentation

**Model Categories**:

#### 1. **Data Objects**
- `NewsArticle`: External news articles
- `CrisisLocation`: Geographic location details
- `CrisisTrend`: Trend analysis results

#### 2. **Processing Results**
- `ClassificationResult`: ML model output
- `AnomalyAlert`: Detected anomalies
- `AnalysisPipeline`: Pipeline execution trace

#### 3. **Main Alert Model**
- `CrisisAlert`: Primary output object combining all data

#### 4. **API Models**
- `NewsArticleRequest`: API request format
- `AlertResponse`: Standardized response wrapper
- `ReportResponse`: Daily report format

#### 5. **Enums**
- `CrisisCategory`: 7 crisis type categories
- `RiskLevel`: 4 severity levels

**Benefits**:
- Automatic validation on construction
- Type hints for IDE autocomplete
- JSON serialization for API responses  
- OpenAPI schema generation for Swagger docs

---

## Integration Points

### 1. **DigitalOcean Gradient AI Classification**

**Configuration**:
```
GRADIENT_API_TOKEN: API authentication token
GRADIENT_WORKSPACE_ID: Workspace identifier
CLASSIFICATION_ENDPOINT: Model inference URL
```

**Flow**:
```
Article Text
    ↓
classification_service.classify_article()
    ↓
POST {CLASSIFICATION_ENDPOINT}
    ↓
Gradient AI (GPU inference)
    ↓
ClassificationResult
```

**Fallback**: Local keyword-based classification if endpoint unavailable

---

### 2. **DigitalOcean Gradient AI LLM**

**Configuration**:
```
GRADIENT_API_TOKEN: API authentication token
LLM_ENDPOINT: LLM inference URL
LLM_MODEL: Model name (e.g., mistral-7b)
```

**Flow**:
```
Crisis Data + Prompt Template
    ↓
explanation_service.generate_alert_explanation()
    ↓
POST {LLM_ENDPOINT}
    ↓
Gradient AI LLM
    ↓
Human-Readable Explanation
```

**Fallback**: Template-based explanations if endpoint unavailable

---

## Data Flow Example: Complete Crisis Detection

```
1. News Fetching
   POST /api/v1/news
   → news_service.fetch_news()
   → NewsAPI HTTP request
   → filter_by_keywords()
   → List[NewsArticle]

2. Classification
   POST /api/v1/classify
   → classification_service.batch_classify()
   → Gradient AI endpoint (GPU)
   → ClassificationResult[]

3. Anomaly Detection (Background)
   → anomaly_service.detect_anomalies()
   → Analyze mention frequencies
   → AnomalyAlert[]

4. Explanation Generation
   → explanation_service.generate_alert_explanation()
   → Gradient AI LLM endpoint
   → AI-generated text

5. Alert Generation
   → alert_service.generate_alert()
   → Risk score calculation
   → Deduplication check
   → Recommended actions
   → CrisisAlert

6. Real-Time Dashboard
   → React frontend fetches from /api/v1/alerts
   → Displays map, trends, alerts
   → User can trigger /api/v1/analyze for custom articles
```

---

## Performance Optimization Strategies

### 1. **Batch Processing**
- Use `batch_classify()` instead of individual classifications
- Reduce API calls and network overhead

### 2. **Caching**
- Configuration cached with `@lru_cache`
- News service deduplicates URLs
- Alert service deduplicates by region+category

### 3. **Database Indexing** (Future)
- Index on crisis_type, location, timestamp
- Optimize trend and alert queries

### 4. **Async Operations** (Future)
- Make external API calls asynchronous
- Improve response times for concurrent requests

---

## Security Considerations

### 1. **API Keys**
- Never commit `.env` file to git
- Use `.gitignore` to prevent accidental commits
- Rotate keys regularly

### 2. **Authentication** (Future)
- Add JWT token-based authentication
- Rate limiting on endpoints
- Input validation on all requests

### 3. **HTTPS** (Production)
- All Gradient AI calls must use HTTPS
- Certificate validation

### 4. **Error Handling**
- Don't expose sensitive information in error messages
- Log errors for debugging without leaking credentials

---

## Testing Strategy (Recommended)

### Unit Tests
```
tests/
├── test_news_service.py
├── test_classification_service.py
├── test_anomaly_service.py
├── test_alert_service.py
└── test_api_routes.py
```

### Integration Tests
- Test full pipeline with sample data
- Mock Gradient AI endpoints

### Load Tests
- Stress test batch classification
- Monitor response times under load

---

## Deployment Checklist

- [ ] Set `DEBUG=False` in production
- [ ] Configure specific CORS origins
- [ ] Set up database (PostgreSQL)
- [ ] Deploy to DigitalOcean App Platform
- [ ] Configure monitoring and alerting
- [ ] Set up CI/CD pipeline (GitHub Actions)
- [ ] Enable HTTPS/TLS
- [ ] Implement authentication
- [ ] Set up backup strategy
- [ ] Document API endpoints
- [ ] Create deployment runbook

---

## Next Development Phases

### Phase 2: Database Integration
- PostgreSQL schema design
- SQLAlchemy ORM models
- Migration system
- Data persistence layer

### Phase 3: Frontend Dashboard
- React + Vite setup
- Crisis alert visualization
- Global map with React Leaflet
- Trend charts with Recharts
- Real-time updates via WebSocket

### Phase 4: Advanced Features
- Historical alert tracking
- User preference management
- Webhook notifications
- API rate limiting
- Multi-language support

---

**Document Version**: 1.0  
**Last Updated**: March 2024  
**Status**: STEP 1 COMPLETE - Backend architecture ready for testing and Gradient AI integration
