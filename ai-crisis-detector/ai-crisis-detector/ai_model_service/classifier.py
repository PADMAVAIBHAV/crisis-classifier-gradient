"""
Crisis Classification Model Module

This module loads and uses the HuggingFace DeBERTa v3 zero-shot classification model
to classify news articles into crisis categories.

Model: MoritzLaurer/deberta-v3-large-zeroshot-v2.0
Task: Zero-shot multi-label classification for crisis detection

The model is loaded once at startup and reused for all predictions to optimize performance.
"""

import torch
from transformers import pipeline
import logging
from typing import Dict, List, Tuple
import time

logger = logging.getLogger(__name__)


# Crisis category labels for classification
CRISIS_LABELS = [
    "natural disaster",
    "food crisis",
    "disease outbreak",
    "political unrest",
    "economic crisis",
    "conflict or war"
]

# Multi-label hypothesis templates for zero-shot classification
LABEL_TEMPLATES = [
    "This article discusses {}.",
    "The article is about {}.",
    "The text mentions {}.",
    "This news relates to {}."
]


class CrisisClassifier:
    """
    Zero-shot crisis classification using DeBERTa v3.
    
    This classifier uses the MoritzLaurer/deberta-v3-large-zeroshot-v2.0 model
    to classify news articles into crisis categories without fine-tuning.
    
    Attributes:
        model_name (str): HuggingFace model identifier
        device (int): GPU device ID if available, else CPU (-1)
        pipeline: Transformers pipeline for zero-shot classification
        labels (List[str]): Crisis category labels
    """
    
    def __init__(self, model_name: str = "MoritzLaurer/deberta-v3-large-zeroshot-v2.0"):
        """
        Initialize the crisis classifier.
        
        Args:
            model_name (str): HuggingFace model identifier.
                             Default: deberta-v3-large-zeroshot-v2.0
        
        Raises:
            RuntimeError: If model fails to load
        """
        self.model_name = model_name
        self.labels = CRISIS_LABELS
        
        # Detect GPU availability
        self.device = self._detect_device()
        
        logger.info(f"Loading model: {self.model_name}")
        logger.info(f"Using device: {'GPU' if self.device == 0 else 'CPU'}")
        
        try:
            # Load zero-shot classification pipeline
            self.pipeline = pipeline(
                "zero-shot-classification",
                model=self.model_name,
                device=self.device,
                multi_label=True,
                verbose=False
            )
            logger.info("✓ Model loaded successfully")
            logger.info(f"✓ Available labels: {', '.join(self.labels)}")
        except Exception as e:
            logger.error(f"Failed to load model: {str(e)}")
            raise RuntimeError(f"Model initialization failed: {str(e)}")
    
    @staticmethod
    def _detect_device() -> int:
        """
        Detect GPU availability.
        
        Returns:
            int: 0 if GPU available, -1 for CPU
        """
        if torch.cuda.is_available():
            device_count = torch.cuda.device_count()
            device_name = torch.cuda.get_device_name(0)
            logger.info(f"GPU detected: {device_name} ({device_count} device(s))")
            return 0
        else:
            logger.warning("No GPU detected, using CPU (will be slower)")
            return -1
    
    def classify(self, text: str, threshold: float = 0.1) -> Dict:
        """
        Classify a text into crisis categories.
        
        Args:
            text (str): News article text to classify
            threshold (float): Minimum confidence threshold (0.0-1.0)
        
        Returns:
            Dict: Classification result with:
                - label: Top predicted crisis category
                - confidence: Confidence score for top prediction
                - all_scores: Dict of all categories and their scores
                - processing_time_ms: Processing time in milliseconds
        
        Example:
            >>> classifier = CrisisClassifier()
            >>> result = classifier.classify("Severe flooding in Bangladesh...")
            >>> print(result['label'])
            'natural disaster'
        """
        start_time = time.time()
        
        if not text or not isinstance(text, str):
            logger.warning("Invalid input: text must be non-empty string")
            raise ValueError("Text must be a non-empty string")
        
        # Truncate very long texts to optimize processing
        # DeBERTa handles max 512 tokens, ~2000 chars is safe
        text_truncated = text[:2000] if len(text) > 2000 else text
        
        try:
            # Run zero-shot classification
            result = self.pipeline(
                text_truncated,
                self.labels,
                hypothesis_template="This text is about {}."
            )
            
            # Process results
            processing_time = (time.time() - start_time) * 1000  # Convert to ms
            
            # Build scores dictionary
            all_scores = {
                label: float(score) 
                for label, score in zip(result["labels"], result["scores"])
            }
            
            # Get top prediction
            top_label = result["labels"][0]
            top_score = float(result["scores"][0])
            
            output = {
                "label": top_label,
                "confidence": top_score,
                "all_scores": all_scores,
                "processing_time_ms": round(processing_time, 2)
            }
            
            logger.debug(f"Classified: {text[:50]}... → {top_label} ({top_score:.2f})")
            
            return output
            
        except Exception as e:
            logger.error(f"Classification error: {str(e)}")
            raise RuntimeError(f"Classification failed: {str(e)}")
    
    def batch_classify(
        self, 
        texts: List[str], 
        threshold: float = 0.1
    ) -> List[Dict]:
        """
        Classify multiple texts efficiently.
        
        Args:
            texts (List[str]): List of texts to classify
            threshold (float): Minimum confidence threshold
        
        Returns:
            List[Dict]: List of classification results
        """
        if not texts or not isinstance(texts, list):
            raise ValueError("Texts must be a non-empty list")
        
        logger.info(f"Batch classifying {len(texts)} texts")
        start_time = time.time()
        
        results = []
        for i, text in enumerate(texts, 1):
            try:
                result = self.classify(text, threshold)
                results.append(result)
            except Exception as e:
                logger.warning(f"Failed to classify text {i}: {str(e)}")
                results.append({
                    "label": "unknown",
                    "confidence": 0.0,
                    "all_scores": {},
                    "error": str(e)
                })
        
        total_time = (time.time() - start_time) * 1000
        logger.info(f"Batch processing completed in {total_time:.2f}ms")
        
        return results
    
    def get_info(self) -> Dict:
        """
        Get information about the classifier.
        
        Returns:
            Dict: Classifier metadata and configuration
        """
        return {
            "model_name": self.model_name,
            "device": "GPU" if self.device == 0 else "CPU",
            "labels": self.labels,
            "num_labels": len(self.labels),
            "status": "ready"
        }


# Global classifier instance (lazy-loaded at first use)
_classifier_instance = None


def get_classifier() -> CrisisClassifier:
    """
    Get or create the global classifier instance (singleton pattern).
    
    Returns:
        CrisisClassifier: Initialized classifier instance
    """
    global _classifier_instance
    if _classifier_instance is None:
        _classifier_instance = CrisisClassifier()
    return _classifier_instance
