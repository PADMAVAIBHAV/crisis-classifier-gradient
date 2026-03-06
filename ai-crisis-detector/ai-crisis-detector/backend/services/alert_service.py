"""
Alert Generation and Management Service

This module handles creation, management, and delivery of crisis alerts.

Features:
- Generates structured crisis alerts from classification and anomaly results
- Calculates risk scores based on multiple factors
- Manages alert deduplication and filtering
- Tracks alert history
- Provides alert querying and filtering capabilities

Risk Score Calculation:
- Classification confidence: 40%
- Mention spike magnitude: 30%
- Article recency: 20%
- Regional risk factor: 10%
"""

import logging
import hashlib
import uuid
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from backend.config import settings
from backend.models import (
    CrisisAlert, CrisisCategory, CrisisLocation, RiskLevel,
    NewsArticle, ClassificationResult
)
from backend.services.explanation_service import explanation_service
from backend.services.news_service import news_service

logger = logging.getLogger(__name__)


class AlertService:
    """
    Service for generating and managing crisis alerts.
    
    Orchestrates the creation of structured alerts from classification
    and anomaly detection results.
    """
    
    def __init__(self):
        """Initialize alert service."""
        self.risk_threshold = settings.RISK_SCORE_THRESHOLD
        self.confidence_threshold = settings.CONFIDENCE_THRESHOLD
        
        # Alert history for deduplication
        self.alert_history: Dict[str, CrisisAlert] = {}
        self.alert_dedup_window = timedelta(hours=6)  # 6-hour dedup window
    
    def generate_alert(
        self,
        articles: List[NewsArticle],
        classification: ClassificationResult,
        mentions_spike: Optional[float] = None
    ) -> Optional[CrisisAlert]:
        """
        Generate a crisis alert from classified articles.
        
        Args:
            articles: Source articles triggering the alert
            classification: Classification result
            mentions_spike: Optional spike magnitude from anomaly detection
            
        Returns:
            CrisisAlert if criteria met, else None
        """
        # Calculate risk score
        risk_score = self._calculate_risk_score(
            classification.confidence,
            mentions_spike
        )
        
        # Check if alert meets minimum thresholds
        if risk_score < self.risk_threshold:
            logger.debug(
                f"Alert below threshold (score: {risk_score:.2f} < "
                f"{self.risk_threshold:.2f})"
            )
            return None
        
        # Extract location from articles
        location = self._extract_location(articles)
        
        # Determine risk level
        risk_level = self._score_to_risk_level(risk_score)
        
        # Check for duplicate alerts
        alert_key = self._generate_alert_key(
            classification.category,
            location
        )
        
        if self._is_duplicate_alert(alert_key):
            logger.debug(f"Duplicate alert detected for {alert_key}")
            return None
        
        # Generate alert ID
        alert_id = str(uuid.uuid4())
        
        # Generate AI explanation
        # Create temporary alert for explanation generation
        temp_alert = CrisisAlert(
            id=alert_id,
            crisis_type=classification.category,
            location=location,
            risk_level=risk_level,
            risk_score=risk_score,
            confidence=classification.confidence,
            detected_at=datetime.utcnow(),
            source_articles=articles,
            ai_explanation="Generating..."
        )
        
        ai_explanation = explanation_service.generate_alert_explanation(
            temp_alert
        )
        
        # Generate recommended actions
        actions = explanation_service.generate_recommended_actions(temp_alert)
        
        # Create final alert
        alert = CrisisAlert(
            id=alert_id,
            crisis_type=classification.category,
            location=location,
            risk_level=risk_level,
            risk_score=risk_score,
            confidence=classification.confidence,
            detected_at=datetime.utcnow(),
            source_articles=articles,
            ai_explanation=ai_explanation,
            recommended_actions=actions
        )
        
        # Store in history for deduplication
        self.alert_history[alert_key] = alert
        
        logger.info(
            f"Generated {risk_level.value} alert for "
            f"{classification.category.value} in {location.country}"
        )
        
        return alert
    
    def batch_generate_alerts(
        self,
        articles_by_category: Dict[CrisisCategory, List[NewsArticle]],
        classifications: Dict[str, ClassificationResult],
        anomalies: Optional[Dict[CrisisCategory, float]] = None
    ) -> List[CrisisAlert]:
        """
        Generate multiple alerts efficiently.
        
        Args:
            articles_by_category: Articles grouped by category
            classifications: Classification results
            anomalies: Optional anomaly spike data
            
        Returns:
            List of generated CrisisAlert objects
        """
        alerts = []
        
        for category, articles in articles_by_category.items():
            if not articles:
                continue
            
            # Find classification for first article
            first_url = articles[0].url
            classification = classifications.get(first_url)
            
            if not classification:
                continue
            
            # Get anomaly spike if available
            spike = anomalies.get(category) if anomalies else None
            
            # Generate alert
            alert = self.generate_alert(articles, classification, spike)
            
            if alert:
                alerts.append(alert)
        
        return alerts
    
    def _calculate_risk_score(
        self,
        confidence: float,
        mentions_spike: Optional[float] = None
    ) -> float:
        """
        Calculate risk score using weighted factors.
        
        Args:
            confidence: Classification confidence (0-1)
            mentions_spike: Optional spike magnitude (1.0 = baseline)
            
        Returns:
            Combined risk score (0-1)
        """
        # Base risk from confidence (40% weight)
        confidence_component = confidence * 0.4
        
        # Risk from mention spike (30% weight)
        spike_component = 0.0
        if mentions_spike is not None:
            # Normalize spike: 0 = no spike, 1.0 = 10x spike
            normalized_spike = min(mentions_spike / 10.0, 1.0)
            spike_component = normalized_spike * 0.3
        
        # Recency bonus (20% weight) - articles from last 24h
        recency_component = 0.2  # Simplified; could check article dates
        
        # Combined score
        risk_score = confidence_component + spike_component + recency_component
        
        return min(risk_score, 1.0)
    
    def _score_to_risk_level(self, score: float) -> RiskLevel:
        """
        Convert numerical score to risk level.
        
        Args:
            score: Risk score (0-1)
            
        Returns:
            RiskLevel enum value
        """
        if score >= 0.8:
            return RiskLevel.CRITICAL
        elif score >= 0.6:
            return RiskLevel.HIGH
        elif score >= 0.4:
            return RiskLevel.MEDIUM
        else:
            return RiskLevel.LOW
    
    def _extract_location(self, articles: List[NewsArticle]) -> CrisisLocation:
        """
        Extract geographic location from articles.
        
        Args:
            articles: Articles to extract location from
            
        Returns:
            CrisisLocation with detected region and country
        """
        regions = {}
        
        # Count region mentions
        for article in articles:
            region = news_service.get_region_from_article(article)
            if region:
                regions[region] = regions.get(region, 0) + 1
        
        # Get most common region
        if regions:
            top_region = max(regions.items(), key=lambda x: x[1])[0]
            
            # Map region to country (simplified)
            region_to_country = {
                "East Africa": "Kenya",
                "South Africa": "South Africa",
                "South America": "Brazil",
                "Southeast Asia": "Thailand",
                "Middle East": "Yemen",
                "Europe": "Ukraine"
            }
            
            country = region_to_country.get(top_region, "Unknown")
        else:
            top_region = "Unknown"
            country = "Unknown"
        
        return CrisisLocation(
            region=top_region,
            country=country
        )
    
    def _generate_alert_key(
        self,
        category: CrisisCategory,
        location: CrisisLocation
    ) -> str:
        """
        Generate unique key for deduplication.
        
        Args:
            category: Crisis category
            location: Location
            
        Returns:
            Unique string key
        """
        key_str = f"{category.value}:{location.country}"
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def _is_duplicate_alert(self, alert_key: str) -> bool:
        """
        Check if alert is a duplicate based on key and time window.
        
        Args:
            alert_key: Alert deduplication key
            
        Returns:
            True if duplicate, False otherwise
        """
        if alert_key not in self.alert_history:
            return False
        
        # Check if previous alert is within dedup window
        prev_alert = self.alert_history[alert_key]
        time_since_prev = datetime.utcnow() - prev_alert.detected_at
        
        return time_since_prev < self.alert_dedup_window
    
    def filter_alerts_by_severity(
        self,
        alerts: List[CrisisAlert],
        min_level: RiskLevel = RiskLevel.MEDIUM
    ) -> List[CrisisAlert]:
        """
        Filter alerts by minimum severity level.
        
        Args:
            alerts: Alerts to filter
            min_level: Minimum risk level to include
            
        Returns:
            Filtered list of alerts
        """
        severity_order = [RiskLevel.LOW, RiskLevel.MEDIUM, RiskLevel.HIGH, RiskLevel.CRITICAL]
        min_index = severity_order.index(min_level)
        
        return [
            alert for alert in alerts
            if severity_order.index(alert.risk_level) >= min_index
        ]
    
    def get_alerts_summary(
        self,
        alerts: List[CrisisAlert]
    ) -> Dict:
        """
        Generate summary statistics for alerts.
        
        Args:
            alerts: Alerts to summarize
            
        Returns:
            Dictionary with summary data
        """
        return {
            "total_alerts": len(alerts),
            "critical_count": sum(1 for a in alerts if a.risk_level == RiskLevel.CRITICAL),
            "high_count": sum(1 for a in alerts if a.risk_level == RiskLevel.HIGH),
            "by_category": self._count_by_category(alerts),
            "by_region": self._count_by_region(alerts),
            "average_confidence": (
                sum(a.confidence for a in alerts) / len(alerts) if alerts else 0.0
            )
        }
    
    def _count_by_category(self, alerts: List[CrisisAlert]) -> Dict[str, int]:
        """Count alerts by crisis category."""
        counts = {}
        for alert in alerts:
            category = alert.crisis_type.value
            counts[category] = counts.get(category, 0) + 1
        return counts
    
    def _count_by_region(self, alerts: List[CrisisAlert]) -> Dict[str, int]:
        """Count alerts by geographic region."""
        counts = {}
        for alert in alerts:
            region = alert.location.region
            counts[region] = counts.get(region, 0) + 1
        return counts


# Create singleton instance
alert_service = AlertService()
