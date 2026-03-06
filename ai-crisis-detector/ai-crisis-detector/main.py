"""
AI Global Knowledge Crisis Detector - Main Application

This is the entry point for the FastAPI application.

The application orchestrates the complete crisis detection pipeline:
1. News Collection: Fetches articles from global news sources
2. Classification: Uses Gradient AI to classify articles by crisis type
3. Anomaly Detection: Identifies unusual spikes in crisis signals
4. Explanation: Generates human-readable explanations via LLM
5. Alert Generation: Creates structured alerts for critical situations
6. Dashboard: Provides API for React frontend visualization

To run:
    uvicorn main:app --reload

To view API documentation:
    Navigate to http://localhost:8000/docs (Swagger UI)
    Or http://localhost:8000/redoc (ReDoc)
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
import logging
from datetime import datetime

from backend.config import settings
from backend.logger import logger, setup_logging
from backend.api import router as api_router

# Setup logging
setup_logging()

# Create FastAPI app
app = FastAPI(
    title="AI Global Knowledge Crisis Detector",
    description="AI-powered system for detecting early signals of worldwide crises using news data and deep learning models.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# ============================================
# MIDDLEWARE
# ============================================

# CORS Middleware - Allow cross-origin requests from React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: Configure specific origins in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Trusted Host Middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "*.digitalocean.com"]
)


# ============================================
# EVENT HANDLERS
# ============================================

@app.on_event("startup")
async def startup_event():
    """Called when application starts."""
    logger.info("=" * 60)
    logger.info("AI Global Knowledge Crisis Detector - STARTUP")
    logger.info("=" * 60)
    logger.info(f"Version: 1.0.0")
    logger.info(f"Timestamp: {datetime.utcnow().isoformat()}")
    logger.info(f"Debug Mode: {settings.DEBUG}")
    logger.info(f"Log Level: {settings.LOG_LEVEL}")
    logger.info("")
    logger.info("Configured Services:")
    logger.info(f"  - NewsAPI: {'Enabled' if settings.NEWS_API_KEY else 'Disabled'}")
    logger.info(f"  - GDELT: {'Enabled' if settings.GDELT_API_ENABLED else 'Disabled'}")
    logger.info(f"  - Gradient AI: {'Enabled' if settings.GRADIENT_API_TOKEN else 'Disabled'}")
    logger.info("")
    logger.info("Anomaly Detection:")
    logger.info(f"  - Threshold: {settings.ANOMALY_THRESHOLD}x")
    logger.info(f"  - Window Size: {settings.WINDOW_SIZE} days")
    logger.info("")


@app.on_event("shutdown")
async def shutdown_event():
    """Called when application shuts down."""
    logger.info("=" * 60)
    logger.info("AI Global Knowledge Crisis Detector - SHUTDOWN")
    logger.info("=" * 60)


# ============================================
# ROUTES
# ============================================

# Include API routes
app.include_router(api_router)


# ============================================
# ROOT ENDPOINT
# ============================================

@app.get("/")
async def root():
    """Root endpoint with API documentation."""
    return {
        "name": "AI Global Knowledge Crisis Detector",
        "version": "1.0.0",
        "status": "operational",
        "documentation": "/docs",
        "api_prefix": "/api/v1",
        "endpoints": {
            "news": "POST /api/v1/news",
            "classify": "POST /api/v1/classify",
            "trends": "GET /api/v1/trends",
            "alerts": "GET /api/v1/alerts",
            "analyze": "POST /api/v1/analyze",
            "report": "GET /api/v1/report",
            "status": "GET /api/v1/status"
        }
    }


# ============================================
# ERROR HANDLERS
# ============================================

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "timestamp": datetime.utcnow().isoformat()
        }
    )


# ============================================
# MAIN
# ============================================

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
