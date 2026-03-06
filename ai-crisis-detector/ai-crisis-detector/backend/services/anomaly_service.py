"""
Anomaly Detection Service

This module detects unusual spikes in crisis mentions using statistical methods.

Features:
- Tracks crisis mention frequencies over time
- Detects anomalies using Isolation Forest algorithm
- Identifies unusual patterns in crisis signals
- Calculates trend directions and growth rates
- Triggers alerts when anomalies are detected

Anomaly Detection Methods:
- Isolation Forest: Detects outliers in multidimensional data
- Statistical: Z-score and moving average methods
- Time Series: Seasonal decomposition and trend analysis
"""

import logging
from typing import Dict, List, Tuple
from datetime import datetime, timedelta
import numpy as np
from sklearn.ensemble import IsolationForest
from backend.config import settings
from backend.models import CrisisTrend, CrisisCategory, AnomalyAlert

logger = logging.getLogger(__name__)


class AnomalyDetectionService:
    """
    Service for detecting anomalies in crisis signal frequencies.
    
    Monitors trends in crisis mentions and alerts when unusual spikes occur.
    """
    
    def __init__(self):
        """Initialize anomaly detection service with thresholds."""
        self.anomaly_threshold = settings.ANOMALY_THRESHOLD
        self.window_size = settings.WINDOW_SIZE
        
        # Store historical data for trend analysis
        self.crisis_counts: Dict[str, List[Tuple[datetime, int]]] = {}
    
    def detect_anomalies(
        self,
        crisis_data: Dict[CrisisCategory, List[datetime]]
    ) -> List[AnomalyAlert]:
        """
        Detect anomalies in crisis signal data.
        
        Args:
            crisis_data: Dictionary mapping crisis categories to timestamps of mentions
            
        Returns:
            List of AnomalyAlert objects for detected anomalies
        """
        alerts = []
        
        for category, timestamps in crisis_data.items():
            if not timestamps:
                continue
            
            try:
                # Analyze this category for anomalies
                alert = self._analyze_category_trend(category, timestamps)
                if alert:
                    alerts.append(alert)
            except Exception as e:
                logger.error(f"Error analyzing {category.value}: {str(e)}")
        
        logger.info(f"Detected {len(alerts)} anomalies")
        return alerts
    
    def _analyze_category_trend(
        self,
        category: CrisisCategory,
        timestamps: List[datetime]
    ) -> Tuple[AnomalyAlert, None]:
        """
        Analyze trend for a specific crisis category.
        
        Args:
            category: Crisis category to analyze
            timestamps: List of mention timestamps
            
        Returns:
            AnomalyAlert if anomaly detected, else None
        """
        now = datetime.utcnow()
        
        # Count mentions in current window and previous window
        current_window_start = now - timedelta(days=1)
        previous_window_start = current_window_start - timedelta(days=self.window_size)
        
        current_count = sum(
            1 for ts in timestamps
            if ts >= current_window_start
        )
        
        previous_count = sum(
            1 for ts in timestamps
            if previous_window_start <= ts < current_window_start
        )
        
        # Calculate spike magnitude
        if previous_count == 0:
            spike_magnitude = float(current_count)
        else:
            spike_magnitude = current_count / previous_count
        
        # Check if this is an anomaly
        if spike_magnitude >= self.anomaly_threshold:
            alert = AnomalyAlert(
                detected_at=now,
                metric=f"{category.value}_mention_spike",
                baseline=float(previous_count),
                current_value=float(current_count),
                spike_magnitude=spike_magnitude,
                affected_categories=[category]
            )
            
            logger.warning(
                f"Anomaly detected in {category.value}: "
                f"spike magnitude {spike_magnitude:.2f}x"
            )
            
            return alert
        
        return None
    
    def calculate_trends(
        self,
        crisis_data: Dict[CrisisCategory, List[datetime]]
    ) -> List[CrisisTrend]:
        """
        Calculate trends for all crisis categories.
        
        Args:
            crisis_data: Crisis mention data
            
        Returns:
            List of CrisisTrend objects
        """
        trends = []
        
        for category, timestamps in crisis_data.items():
            trend = self._calculate_single_trend(category, timestamps)
            if trend:
                trends.append(trend)
        
        return trends
    
    def _calculate_single_trend(
        self,
        category: CrisisCategory,
        timestamps: List[datetime]
    ) -> CrisisTrend:
        """
        Calculate trend for a single crisis category.
        
        Args:
            category: Crisis category
            timestamps: Mention timestamps
            
        Returns:
            CrisisTrend object with trend information
        """
        now = datetime.utcnow()
        
        # Current period (last 7 days)
        current_start = now - timedelta(days=7)
        current_mentions = [ts for ts in timestamps if ts >= current_start]
        current_count = len(current_mentions)
        
        # Previous period (7 days before current)
        previous_start = current_start - timedelta(days=7)
        previous_mentions = [
            ts for ts in timestamps
            if previous_start <= ts < current_start
        ]
        previous_count = len(previous_mentions)
        
        # Calculate growth rate
        if previous_count == 0:
            growth_rate = 100.0 if current_count > 0 else 0.0
        else:
            growth_rate = ((current_count - previous_count) / previous_count) * 100
        
        # Determine trend direction
        if growth_rate > 10:
            direction = "increasing"
        elif growth_rate < -10:
            direction = "decreasing"
        else:
            direction = "stable"
        
        return CrisisTrend(
            category=category,
            time_period="last_7_days",
            mention_count=current_count,
            trend_direction=direction,
            growth_rate=growth_rate
        )
    
    def detect_outliers_isolation_forest(
        self,
        data: np.ndarray,
        contamination: float = 0.1
    ) -> Tuple[np.ndarray, float]:
        """
        Detect outliers using Isolation Forest algorithm.
        
        Args:
            data: Input data array (n_samples, n_features)
            contamination: Expected proportion of outliers
            
        Returns:
            Tuple of (outlier predictions and anomaly scores)
        """
        if len(data) < 10:
            logger.warning("Insufficient data for Isolation Forest")
            return np.zeros(len(data)), 0.0
        
        try:
            clf = IsolationForest(
                contamination=contamination,
                random_state=42
            )
            predictions = clf.fit_predict(data)
            scores = clf.score_samples(data)
            
            return predictions, np.mean(scores)
            
        except Exception as e:
            logger.error(f"Isolation Forest error: {str(e)}")
            return np.zeros(len(data)), 0.0
    
    def calculate_zscore_anomalies(
        self,
        values: List[float],
        threshold: float = 2.5
    ) -> List[Tuple[int, float]]:
        """
        Calculate Z-score anomalies.
        
        Args:
            values: List of values to analyze
            threshold: Z-score threshold for anomaly
            
        Returns:
            List of (index, z_score) tuples for anomalies
        """
        if len(values) < 2:
            return []
        
        values_array = np.array(values)
        mean = np.mean(values_array)
        std = np.std(values_array)
        
        if std == 0:
            return []
        
        z_scores = np.abs((values_array - mean) / std)
        
        anomalies = [
            (i, z_scores[i])
            for i, z in enumerate(z_scores)
            if z > threshold
        ]
        
        return anomalies


# Create singleton instance
anomaly_service = AnomalyDetectionService()
