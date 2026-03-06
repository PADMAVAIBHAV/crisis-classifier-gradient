"""
Crisis Classification Service

This module implements crisis classification using deep learning models.

Features:
- Integrates with DigitalOcean Gradient AI for model inference
- Classifies news articles into crisis categories
- Provides confidence scores for each classification
- Handles model loading and inference

Classification Categories:
- Natural Disasters (floods, earthquakes, wildfires, etc.)
- Disease Outbreaks (pandemic, epidemic, health crisis)
- Food Crisis (famine, drought, food shortage)
- Political Unrest (protests, strikes, coups)
- Economic Crisis (recession, hyperinflation, unemployment)
- Health Emergency
- Conflict (war, armed conflict)
"""

import logging
import json
import time
from typing import Dict, Optional, Tuple
import requests
from backend.config import settings
from backend.models import ClassificationResult, CrisisCategory, NewsArticle

logger = logging.getLogger(__name__)


class ClassificationService:
    """
    Service for classifying news articles into crisis categories.
    
    Uses DigitalOcean Gradient AI inference endpoints for scalable,
    production-ready classification.
    """
    
    def __init__(self):
        """Initialize classification service with model configuration."""
        self.gradient_api_token = settings.GRADIENT_API_TOKEN
        self.gradient_workspace_id = settings.GRADIENT_WORKSPACE_ID
        self.gradient_base_url = settings.GRADIENT_BASE_URL
        self.classification_endpoint = settings.CLASSIFICATION_ENDPOINT
        self.model_name = settings.CLASSIFICATION_MODEL
        
        # Crisis categories with descriptions for better classification
        self.categories = {
            CrisisCategory.NATURAL_DISASTER: [
                "flood", "earthquake", "hurricane", "wildfire", "tsunami",
                "storm", "avalanche", "landslide", "drought",  "volcanic"
            ],
            CrisisCategory.DISEASE_OUTBREAK: [
                "outbreak", "pandemic", "epidemic", "disease", "virus",
                "infection", "epidemic", "health crisis", "healthcare emergency"
            ],
            CrisisCategory.FOOD_CRISIS: [
                "food shortage", "famine", "hunger", "drought crops",
                "agricultural collapse", "malnutrition", "food insecurity"
            ],
            CrisisCategory.POLITICAL_UNREST: [
                "protest", "riot", "strike", "coup", "rebellion",
                "unrest", "uprising", "civil unrest", "political crisis"
            ],
            CrisisCategory.ECONOMIC_CRISIS: [
                "recession", "inflation", "unemployment", "economic crisis",
                "market crash", "banking crisis", "currency collapse"
            ],
            CrisisCategory.HEALTH_EMERGENCY: [
                "health emergency", "hospital", "healthcare", "medical crisis",
                "epidemic", "public health"
            ],
            CrisisCategory.CONFLICT: [
                "war", "armed conflict", "military", "combat", "warfare",
                "battle", "territorial dispute"
            ]
        }
    
    def classify_article(self, article: NewsArticle) -> ClassificationResult:
        """
        Classify a news article into a crisis category.
        
        Args:
            article: NewsArticle to classify
            
        Returns:
            ClassificationResult with category, confidence, and scores
            
        Raises:
            Exception: If classification fails
        """
        start_time = time.time()
        
        try:
            if self.classification_endpoint:
                # Use Gradient AI inference endpoint if configured
                result = self._classify_via_gradient_ai(article)
            else:
                # Fallback to local keyword-based classification
                logger.warning("Gradient AI endpoint not configured, using fallback method")
                result = self._classify_local(article)
            
            # Add processing time
            processing_time_ms = (time.time() - start_time) * 1000
            result.processing_time_ms = processing_time_ms
            
            logger.info(
                f"Classified '{article.title[:50]}...' as {result.category.value} "
                f"(confidence: {result.confidence:.2f})"
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Classification error: {str(e)}")
            # Return default classification on error
            return ClassificationResult(
                category=CrisisCategory.OTHER,
                confidence=0.0,
                scores={cat.value: 0.0 for cat in CrisisCategory},
                processing_time_ms=(time.time() - start_time) * 1000
            )
    
    def _classify_via_gradient_ai(self, article: NewsArticle) -> ClassificationResult:
        """
        Classify article using DigitalOcean Gradient AI endpoint.
        
        Args:
            article: Article to classify
            
        Returns:
            ClassificationResult from Gradient AI
        """
        # Prepare input text
        input_text = f"Title: {article.title}\n\nContent: {article.content[:500]}"
        
        # Prepare request
        headers = {
            "Authorization": f"Bearer {self.gradient_api_token}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "input": input_text,
            "model": self.model_name
        }
        
        try:
            # Call Gradient AI inference endpoint
            response = requests.post(
                self.classification_endpoint,
                json=payload,
                headers=headers,
                timeout=30
            )
            response.raise_for_status()
            
            result_data = response.json()
            
            # Parse Gradient AI response
            # Response format may vary; adjust based on actual API
            category = self._parse_category_from_response(result_data)
            scores = result_data.get("scores", {})
            confidence = max(scores.values()) if scores else 0.0
            
            return ClassificationResult(
                category=category,
                confidence=confidence,
                scores=scores,
                processing_time_ms=0.0  # Will be set by caller
            )
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Gradient AI request failed: {str(e)}")
            # Fallback to local classification
            return self._classify_local(article)
    
    def _classify_local(self, article: NewsArticle) -> ClassificationResult:
        """
        Classify article using keyword matching (fallback method).
        
        Args:
            article: Article to classify
            
        Returns:
            ClassificationResult based on keyword matching
        """
        text = (article.title + " " + article.content).lower()
        
        scores = {}
        
        for category, keywords in self.categories.items():
            # Count keyword matches
            matches = sum(1 for keyword in keywords if keyword in text)
            score = min(matches / len(keywords), 1.0) if keywords else 0.0
            scores[category.value] = score
        
        # Find highest scoring category
        best_category = max(
            scores.items(),
            key=lambda x: x[1]
        )
        
        category = CrisisCategory(best_category[0])
        confidence = best_category[1]
        
        return ClassificationResult(
            category=category,
            confidence=confidence,
            scores=scores,
            processing_time_ms=0.0
        )
    
    def _parse_category_from_response(
        self,
        response: Dict
    ) -> CrisisCategory:
        """
        Parse crisis category from Gradient AI response.
        
        Args:
            response: API response data
            
        Returns:
            Detected CrisisCategory
        """
        # Adjust based on actual Gradient AI response format
        category_str = response.get("category", "other")
        
        try:
            return CrisisCategory(category_str.lower())
        except ValueError:
            return CrisisCategory.OTHER
    
    def batch_classify(
        self,
        articles: list
    ) -> Dict[str, ClassificationResult]:
        """
        Classify multiple articles efficiently.
        
        Args:
            articles: List of articles to classify
            
        Returns:
            Dictionary mapping article URLs to ClassificationResults
        """
        results = {}
        
        for article in articles:
            results[article.url] = self.classify_article(article)
        
        logger.info(f"Batch classified {len(articles)} articles")
        return results


# Create singleton instance
classification_service = ClassificationService()
