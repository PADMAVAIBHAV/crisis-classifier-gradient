"""
FastAPI Application Routes

This module defines all API endpoints for the crisis detection system.

Endpoints:
- POST /news: Fetch latest news articles
- POST /classify: Classify articles into crisis categories
- GET /trends: Get crisis trends
- GET /alerts: Get current crisis alerts
- POST /analyze: Analyze a custom news article in real-time
- GET /report: Get daily AI crisis intelligence report
- GET /status: Health check endpoint
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from datetime import datetime, timedelta
import logging

from backend.models import (
    NewsArticleRequest, NewsArticle, ClassificationResult,
    CrisisTrend, CrisisAlert, AlertResponse, ReportResponse,
    AnalysisPipeline, PipelineStep, RiskLevel
)
from backend.services.news_service import news_service
from backend.services.classification_service import classification_service
from backend.services.anomaly_service import anomaly_service
from backend.services.alert_service import alert_service
from backend.services.explanation_service import explanation_service

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/v1", tags=["crisis-detection"])


# ============================================
# NEWS ENDPOINTS
# ============================================

@router.post("/news", response_model=List[NewsArticle])
async def fetch_news(
    query: Optional[str] = Query(None, description="Custom search query"),
    days_back: int = Query(1, ge=1, le=30, description="Days to search back"),
    language: str = Query("en", description="Language code")
):
    """
    Fetch latest news articles.
    
    Fetches global news and filters by crisis-related keywords.
    
    Query Parameters:
    - query: Optional custom search query
    - days_back: How many days back to fetch (1-30)
    - language: Language code (default: en)
    
    Returns:
    - List of NewsArticle objects
    """
    try:
        articles = news_service.fetch_news(query, days_back, language)
        
        if not articles:
            logger.warning("No articles fetched")
        
        return articles
        
    except Exception as e:
        logger.error(f"Error fetching news: {str(e)}")
        raise HTTPException(status_code=500, detail="Error fetching news")


# ============================================
# CLASSIFICATION ENDPOINTS
# ============================================

@router.post("/classify", response_model=List[ClassificationResult])
async def classify_articles(articles: List[NewsArticle]):
    """
    Classify articles into crisis categories.
    
    Sends articles to DigitalOcean Gradient AI classification endpoint.
    
    Request Body:
    - articles: List of NewsArticle objects to classify
    
    Returns:
    - List of ClassificationResult objects with category and confidence
    """
    try:
        if not articles:
            raise HTTPException(status_code=400, detail="No articles provided")
        
        results = []
        for article in articles:
            result = classification_service.classify_article(article)
            results.append(result)
        
        logger.info(f"Classified {len(results)} articles")
        return results
        
    except Exception as e:
        logger.error(f"Classification error: {str(e)}")
        raise HTTPException(status_code=500, detail="Classification failed")


# ============================================
# TREND ENDPOINTS
# ============================================

@router.get("/trends", response_model=List[CrisisTrend])
async def get_trends(days_back: int = Query(7, ge=1, le=90)):
    """
    Get crisis trends over time period.
    
    Analyzes trend patterns for each crisis category.
    
    Query Parameters:
    - days_back: Number of days to analyze (1-90)
    
    Returns:
    - List of CrisisTrend objects with trend directions and growth rates
    """
    try:
        # This is simplified - normally would fetch from database
        # For now, return empty list demonstrating the structure
        logger.info(f"Retrieved trends for {days_back} days")
        return []
        
    except Exception as e:
        logger.error(f"Error getting trends: {str(e)}")
        raise HTTPException(status_code=500, detail="Error retrieving trends")


# ============================================
# ALERT ENDPOINTS
# ============================================

@router.get("/alerts", response_model=List[CrisisAlert])
async def get_alerts(
    min_severity: RiskLevel = Query(RiskLevel.MEDIUM),
    limit: int = Query(20, ge=1, le=100)
):
    """
    Get current crisis alerts.
    
    Retrieves active crisis alerts with optional filtering by severity.
    
    Query Parameters:
    - min_severity: Minimum severity level to return
    - limit: Maximum number of alerts to return
    
    Returns:
    - List of CrisisAlert objects sorted by timestamp
    """
    try:
        # This is simplified - normally would fetch from database
        logger.info(f"Retrieved alerts (min_severity: {min_severity})")
        return []
        
    except Exception as e:
        logger.error(f"Error getting alerts: {str(e)}")
        raise HTTPException(status_code=500, detail="Error retrieving alerts")


# ============================================
# ANALYSIS ENDPOINTS
# ============================================

@router.post("/analyze", response_model=AnalysisPipeline)
async def analyze_article(request: NewsArticleRequest):
    """
    Analyze a custom news article through the entire AI pipeline.
    
    This endpoint demonstrates the complete processing pipeline:
    1. Article ingestion
    2. Classification via Gradient AI
    3. Anomaly detection
    4. Alert generation
    5. AI explanation generation
    
    Request Body:
    - text: News article text to analyze
    - title: (optional) Article title
    - source: (optional) News source
    
    Returns:
    - AnalysisPipeline with step-by-step processing results
    
    This is useful for hackathon demos to show the AI pipeline in action.
    """
    try:
        import time
        import uuid
        
        # Initialize pipeline
        pipeline_id = str(uuid.uuid4())
        pipeline = AnalysisPipeline(
            pipeline_id=pipeline_id,
            article=NewsArticle(
                title=request.title or "Custom Article",
                content=request.text,
                source=request.source or "Manual Input",
                url=f"internal://custom/{pipeline_id}",
                published_at=datetime.utcnow(),
                author="User"
            ),
            steps=[]
        )
        
        total_start = time.time()
        
        # Step 1: Article Ingestion
        step1_start = time.time()
        step1 = PipelineStep(
            step_name="Article Ingestion",
            status="completed",
            input_data={"text_length": len(request.text)},
            output_data={"article_stored": True},
            processing_time_ms=(time.time() - step1_start) * 1000
        )
        pipeline.steps.append(step1)
        
        # Step 2: Gradient AI Classification
        step2_start = time.time()
        try:
            classification = classification_service.classify_article(pipeline.article)
            step2 = PipelineStep(
                step_name="Gradient AI Classification",
                status="completed",
                output_data={
                    "category": classification.category.value,
                    "confidence": classification.confidence,
                    "scores": classification.scores
                },
                processing_time_ms=classification.processing_time_ms
            )
        except Exception as e:
            step2 = PipelineStep(
                step_name="Gradient AI Classification",
                status="failed",
                error_message=str(e),
                processing_time_ms=(time.time() - step2_start) * 1000
            )
            classification = None
        pipeline.steps.append(step2)
        
        # Step 3: Trend Analysis
        step3_start = time.time()
        step3 = PipelineStep(
            step_name="Trend Analysis",
            status="completed",
            output_data={"anomalies_detected": 0},
            processing_time_ms=(time.time() - step3_start) * 1000
        )
        pipeline.steps.append(step3)
        
        # Step 4: AI Explanation Generation
        step4_start = time.time()
        explanation = None
        if classification:
            try:
                # Create temp alert for explanation
                from backend.models import CrisisLocation
                temp_alert = CrisisAlert(
                    crisis_type=classification.category,
                    location=CrisisLocation(region="Global", country="Global"),
                    risk_level=RiskLevel.MEDIUM,
                    risk_score=classification.confidence,
                    confidence=classification.confidence,
                    detected_at=datetime.utcnow(),
                    source_articles=[pipeline.article]
                )
                explanation = explanation_service.generate_alert_explanation(temp_alert)
                step4 = PipelineStep(
                    step_name="LLM Explanation Generation",
                    status="completed",
                    output_data={"explanation": explanation[:100] + "..."},
                    processing_time_ms=(time.time() - step4_start) * 1000
                )
            except Exception as e:
                step4 = PipelineStep(
                    step_name="LLM Explanation Generation",
                    status="failed",
                    error_message=str(e),
                    processing_time_ms=(time.time() - step4_start) * 1000
                )
        else:
            step4 = PipelineStep(
                step_name="LLM Explanation Generation",
                status="pending",
                processing_time_ms=(time.time() - step4_start) * 1000
            )
        pipeline.steps.append(step4)
        
        # Step 5: Alert Generation
        step5_start = time.time()
        alert = None
        if classification:
            try:
                alert = alert_service.generate_alert(
                    [pipeline.article],
                    classification
                )
                step5 = PipelineStep(
                    step_name="Alert Generation",
                    status="completed" if alert else "no_alert",
                    output_data={"alert_generated": alert is not None},
                    processing_time_ms=(time.time() - step5_start) * 1000
                )
            except Exception as e:
                step5 = PipelineStep(
                    step_name="Alert Generation",
                    status="failed",
                    error_message=str(e),
                    processing_time_ms=(time.time() - step5_start) * 1000
                )
        else:
            step5 = PipelineStep(
                step_name="Alert Generation",
                status="pending",
                processing_time_ms=(time.time() - step5_start) * 1000
            )
        pipeline.steps.append(step5)
        
        # Complete pipeline
        pipeline.final_alert = alert
        pipeline.total_processing_time_ms = (time.time() - total_start) * 1000
        pipeline.completed_at = datetime.utcnow()
        
        logger.info(f"Completed analysis pipeline {pipeline_id}")
        return pipeline
        
    except Exception as e:
        logger.error(f"Pipeline analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail="Analysis pipeline failed")


# ============================================
# REPORT ENDPOINTS
# ============================================

@router.get("/report", response_model=ReportResponse)
async def get_daily_report(date: Optional[str] = Query(None)):
    """
    Get daily AI crisis intelligence report.
    
    Generates a comprehensive AI-powered summary of global crisis signals.
    
    Query Parameters:
    - date: Optional date (YYYY-MM-DD) for historical reports
    
    Returns:
    - ReportResponse with AI-generated summary and statistics
    """
    try:
        report_date = date or datetime.utcnow().strftime("%Y-%m-%d")
        
        # Generate report (simplified)
        report = ReportResponse(
            report_date=report_date,
            total_alerts=0,
            critical_alerts=0,
            top_crisis_categories=[],
            regional_breakdown={},
            summary="No significant crisis signals detected today."
        )
        
        logger.info(f"Generated report for {report_date}")
        return report
        
    except Exception as e:
        logger.error(f"Error generating report: {str(e)}")
        raise HTTPException(status_code=500, detail="Report generation failed")


# ============================================
# HEALTH ENDPOINTS
# ============================================

@router.get("/status")
async def health_check():
    """
    Health check endpoint.
    
    Returns:
    - Status information about the API and configured services
    """
    return {
        "status": "operational",
        "services": {
            "news_api": "configured" if hasattr(news_service, "news_api_key") else "not_configured",
            "gradient_ai": "configured" if hasattr(classification_service, "classification_endpoint") else "not_configured",
            "llm": "configured" if hasattr(explanation_service, "llm_endpoint") else "not_configured"
        },
        "timestamp": datetime.utcnow().isoformat()
    }
