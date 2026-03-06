"""
Configuration Management

This module handles all application configuration including:
- Environment variables
- API keys and endpoints
- Model configurations
- Anomaly detection parameters
- Crisis keyword definitions
- Logging settings

Configuration is loaded from .env file and can be overridden by environment variables.
"""

from pydantic_settings import BaseSettings
from typing import List
import os
from functools import lru_cache


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    All sensitive configuration should be defined here and loaded from .env file.
    """
    
    # === NEWS API CONFIGURATION ===
    NEWS_API_KEY: str = ""
    GDELT_API_ENABLED: bool = False
    MAX_ARTICLES_PER_REQUEST: int = 50
    
    # === DIGITALOCEAN GRADIENT AI CONFIGURATION ===
    GRADIENT_API_TOKEN: str = ""
    GRADIENT_WORKSPACE_ID: str = ""
    GRADIENT_BASE_URL: str = "https://api.gradient.ai/v1"
    
    # === CRISIS CLASSIFICATION MODEL ===
    CLASSIFICATION_MODEL: str = "distilbert-base-uncased-finetuned-sst-2-english"
    CLASSIFICATION_ENDPOINT: str = ""  # Gradient AI endpoint URL
    
    # === LLM FOR EXPLANATION GENERATION ===
    LLM_MODEL: str = "mistral-7b"
    LLM_ENDPOINT: str = ""  # Gradient AI LLM endpoint URL
    
    # === ANOMALY DETECTION SETTINGS ===
    ANOMALY_THRESHOLD: float = 2.5
    WINDOW_SIZE: int = 7  # days
    
    # === APPLICATION SETTINGS ===
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    
    # === CRISIS KEYWORDS ===
    CRISIS_KEYWORDS: str = (
        "flood,drought,earthquake,outbreak,protest,inflation,"
        "food shortage,tsunami,hurricane,wildfire,pandemic,"
        "famine,war,coup,strike,recession,unemployment,healthcare crisis"
    )
    
    # === RISK SCORING ===
    RISK_SCORE_THRESHOLD: float = 0.6
    CONFIDENCE_THRESHOLD: float = 0.7
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
    
    @property
    def keywords_list(self) -> List[str]:
        """Parse crisis keywords from comma-separated string."""
        return [kw.strip().lower() for kw in self.CRISIS_KEYWORDS.split(',')]


@lru_cache()
def get_settings() -> Settings:
    """
    Get application settings (cached for performance).
    
    Returns:
        Settings: Singleton instance of application settings
    """
    return Settings()


# Convenience instance for easy import
settings = get_settings()
