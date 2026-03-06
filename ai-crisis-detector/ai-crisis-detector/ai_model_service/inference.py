"""
Crisis Classification Inference Service

FastAPI service that exposes the DeBERTa v3 zero-shot classifier as a REST API.

Endpoints:
  POST /predict - Classify a news article
  GET /health - Health check
  GET /info - Model information

The model is loaded once at startup (in the lifespan context manager)
and reused for all predictions to optimize performance.

Usage:
    uvicorn inference:app --host 0.0.0.0 --port 8000
    
    Then POST to:
    curl -X POST http://localhost:8000/predict \
      -H "Content-Type: application/json" \
      -d '{"text": "Severe flooding in Bangladesh..."}'
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import logging
import time
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Dict, List, Optional

from classifier import get_classifier, CrisisClassifier

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================
# Request/Response Models
# ============================================

class PredictionRequest(BaseModel):
    """
    Request body for classification prediction.
    
    Attributes:
        text (str): News article text to classify (required)
        threshold (float): Minimum confidence threshold, 0.0-1.0 (optional)
    """
    text: str = Field(
        ..., 
        min_length=10, 
        max_length=5000,
        description="News article text to classify (10-5000 characters)"
    )
    threshold: Optional[float] = Field(
        default=0.1,
        ge=0.0,
        le=1.0,
        description="Minimum confidence threshold (0.0-1.0)"
    )


class ScoresResponse(BaseModel):
    """Confidence scores for all crisis categories."""
    natural_disaster: float
    food_crisis: float
    disease_outbreak: float
    political_unrest: float
    economic_crisis: float
    conflict_or_war: float


class PredictionResponse(BaseModel):
    """
    Response body for classification prediction.
    
    Attributes:
        label: Top predicted crisis category
        confidence: Confidence score for prediction (0.0-1.0)
        all_scores: Confidence scores for all categories
        processing_time_ms: Model inference time in milliseconds
        timestamp: UTC timestamp of prediction
    """
    label: str = Field(..., description="Predicted crisis category")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score")
    all_scores: Dict[str, float] = Field(..., description="Scores for all categories")
    processing_time_ms: float = Field(..., description="Inference time in milliseconds")
    timestamp: str = Field(..., description="UTC timestamp of prediction")


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    model_ready: bool
    device: str
    timestamp: str


class ModelInfoResponse(BaseModel):
    """Model information response."""
    model_name: str
    device: str
    labels: List[str]
    num_labels: int
    status: str


# ============================================
# Application Lifecycle
# ============================================

classifier: Optional[CrisisClassifier] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage application lifespan.
    
    Startup: Load the model once
    Shutdown: Clean up resources
    """
    global classifier
    
    # Startup
    logger.info("=" * 60)
    logger.info("Crisis Classification Service - STARTUP")
    logger.info("=" * 60)
    
    try:
        classifier = get_classifier()
        logger.info("✓ Model loaded successfully")
        logger.info(f"✓ Ready to process predictions")
    except Exception as e:
        logger.error(f"Failed to initialize model: {str(e)}")
        raise
    
    yield
    
    # Shutdown
    logger.info("=" * 60)
    logger.info("Crisis Classification Service - SHUTDOWN")
    logger.info("=" * 60)
    logger.info("Cleaning up resources...")


# Create FastAPI app
app = FastAPI(
    title="Crisis Classification Inference Service",
    description="DeBERTa v3 zero-shot classification for crisis detection",
    version="1.0.0",
    lifespan=lifespan
)


# ============================================
# API Endpoints
# ============================================

@app.post(
    "/predict",
    response_model=PredictionResponse,
    summary="Classify a news article",
    tags=["Prediction"]
)
async def predict(request: PredictionRequest) -> PredictionResponse:
    """
    Classify a news article into a crisis category.
    
    Uses the DeBERTa v3 zero-shot model to predict the crisis category
    with confidence scores for all categories.
    
    Args:
        request: PredictionRequest with text to classify
    
    Returns:
        PredictionResponse with prediction and scores
    
    Raises:
        HTTPException: If model is not ready or prediction fails
    
    Example:
        Request:
        {
            "text": "Severe flooding has displaced thousands in Bangladesh.",
            "threshold": 0.1
        }
        
        Response:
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
    """
    if classifier is None:
        logger.error("Model not initialized")
        raise HTTPException(
            status_code=503,
            detail="Model not initialized. Service unavailable."
        )
    
    try:
        # Perform classification
        result = classifier.classify(request.text, request.threshold)
        
        # Build response
        response = PredictionResponse(
            label=result["label"],
            confidence=result["confidence"],
            all_scores=result["all_scores"],
            processing_time_ms=result["processing_time_ms"],
            timestamp=datetime.utcnow().isoformat() + "Z"
        )
        
        logger.info(f"Prediction: {request.text[:50]}... → {response.label}")
        
        return response
        
    except ValueError as e:
        logger.warning(f"Invalid input: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f"Invalid input: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(e)}"
        )


@app.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
    tags=["System"]
)
async def health() -> HealthResponse:
    """
    Check if the service is healthy and model is ready.
    
    Returns:
        HealthResponse with status and model readiness
    """
    is_ready = classifier is not None
    device = "GPU" if (classifier and classifier.device == 0) else "CPU"
    
    return HealthResponse(
        status="healthy" if is_ready else "initializing",
        model_ready=is_ready,
        device=device,
        timestamp=datetime.utcnow().isoformat() + "Z"
    )


@app.get(
    "/info",
    response_model=ModelInfoResponse,
    summary="Get model information",
    tags=["System"]
)
async def model_info() -> ModelInfoResponse:
    """
    Get information about the loaded model.
    
    Returns:
        ModelInfoResponse with model metadata
    
    Raises:
        HTTPException: If model is not initialized
    """
    if classifier is None:
        raise HTTPException(
            status_code=503,
            detail="Model not initialized"
        )
    
    info = classifier.get_info()
    return ModelInfoResponse(**info)


@app.get("/", tags=["Documentation"])
async def root():
    """
    Root endpoint with API documentation links.
    """
    return {
        "name": "Crisis Classification Inference Service",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "predict": "POST /predict - Classify a news article",
            "health": "GET /health - Health check",
            "info": "GET /info - Model information",
            "docs": "GET /docs - API documentation (Swagger UI)",
            "redoc": "GET /redoc - API documentation (ReDoc)"
        },
        "documentation": "/docs"
    }


# ============================================
# Error Handlers
# ============================================

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
    )


# ============================================
# For local testing
# ============================================

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "inference:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        log_level="info"
    )
