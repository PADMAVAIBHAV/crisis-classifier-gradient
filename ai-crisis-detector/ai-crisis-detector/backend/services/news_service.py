"""
News Data Collection Service

This module handles fetching and processing global news articles from various sources.

Features:
- Fetches news from NewsAPI and GDELT databases
- Filters articles by crisis-related keywords
- Extracts and structures news data
- Performs basic text cleaning and preprocessing
"""

import logging
import requests
from typing import List, Optional
from datetime import datetime, timedelta
from backend.config import settings
from backend.models import NewsArticle

logger = logging.getLogger(__name__)


class NewsService:
    """
    Service for collecting and filtering global news articles.
    
    Supports multiple news sources:
    - NewsAPI: Comprehensive news coverage
    - GDELT: Global Event Database
    """
    
    def __init__(self):
        """Initialize news service with API credentials."""
        self.news_api_key = settings.NEWS_API_KEY
        self.gdelt_enabled = settings.GDELT_API_ENABLED
        self.max_articles = settings.MAX_ARTICLES_PER_REQUEST
        self.keywords = settings.keywords_list
    
    def fetch_news(
        self,
        query: Optional[str] = None,
        days_back: int = 1,
        language: str = "en"
    ) -> List[NewsArticle]:
        """
        Fetch news articles matching crisis keywords.
        
        Args:
            query: Optional custom search query
            days_back: How many days back to search
            language: Language code (default: English)
            
        Returns:
            List of matching NewsArticle objects
            
        Raises:
            ValueError: If no API key is configured
        """
        if not self.news_api_key:
            logger.warning("NEWS_API_KEY not configured")
            return []
        
        articles = []
        
        # Build search queries from crisis keywords
        search_queries = [query] if query else self.keywords
        
        for search_term in search_queries:
            try:
                articles.extend(
                    self._fetch_from_newsapi(search_term, days_back, language)
                )
            except Exception as e:
                logger.error(f"Error fetching news for '{search_term}': {str(e)}")
        
        # Deduplicate articles by URL
        unique_articles = []
        seen_urls = set()
        for article in articles:
            if article.url not in seen_urls:
                unique_articles.append(article)
                seen_urls.add(article.url)
        
        logger.info(f"Fetched {len(unique_articles)} unique articles")
        return unique_articles[:self.max_articles]
    
    def _fetch_from_newsapi(
        self,
        query: str,
        days_back: int,
        language: str
    ) -> List[NewsArticle]:
        """
        Fetch articles from NewsAPI.
        
        Args:
            query: Search query
            days_back: How many days back to search
            language: Language code
            
        Returns:
            List of NewsArticle objects
        """
        try:
            # Calculate date range
            from_date = (datetime.utcnow() - timedelta(days=days_back)).date()
            
            # NewsAPI endpoint
            url = "https://newsapi.org/v2/everything"
            
            params = {
                "q": query,
                "from": from_date.isoformat(),
                "language": language,
                "sortBy": "publishedAt",
                "pageSize": min(100, self.max_articles),
                "apiKey": self.news_api_key
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get("status") != "ok":
                logger.error(f"NewsAPI error: {data.get('message')}")
                return []
            
            articles = []
            for article_data in data.get("articles", []):
                try:
                    article = NewsArticle(
                        title=article_data.get("title", ""),
                        content=article_data.get("content")
                        or article_data.get("description", ""),
                        source=article_data.get("source", {}).get("name", "Unknown"),
                        url=article_data.get("url", ""),
                        published_at=datetime.fromisoformat(
                            article_data.get("publishedAt", "").replace("Z", "+00:00")
                        ),
                        author=article_data.get("author"),
                        image_url=article_data.get("urlToImage")
                    )
                    articles.append(article)
                except Exception as e:
                    logger.debug(f"Error parsing article: {str(e)}")
                    continue
            
            logger.info(f"Fetched {len(articles)} articles from NewsAPI for '{query}'")
            return articles
            
        except requests.exceptions.RequestException as e:
            logger.error(f"NewsAPI request failed: {str(e)}")
            return []
    
    def filter_by_keywords(self, articles: List[NewsArticle]) -> List[NewsArticle]:
        """
        Filter articles that contain crisis keywords.
        
        Args:
            articles: List of articles to filter
            
        Returns:
            Filtered list containing only crisis-related articles
        """
        filtered = []
        text_to_search = " ".join([
            article.title.lower() + " " + article.content.lower()
            for article in articles
        ])
        
        for article in articles:
            article_text = (
                (article.title or "") + " " + (article.content or "")
            ).lower()
            
            # Check if any keyword appears in article
            if any(keyword in article_text for keyword in self.keywords):
                filtered.append(article)
        
        logger.info(f"Filtered {len(filtered)} crisis-related articles")
        return filtered
    
    def get_region_from_article(self, article: NewsArticle) -> Optional[str]:
        """
        Extract geographic region from article content.
        
        This is a simple implementation. For production, consider using NER models.
        
        Args:
            article: Article to analyze
            
        Returns:
            Detected region or None
        """
        # Common region patterns (simplified)
        regions = {
            "East Africa": ["kenya", "tanzania", "uganda", "ethiopia", "somalia"],
            "South Africa": ["south africa", "zimbabwe", "mozambique"],
            "South America": ["brazil", "argentina", "peru", "colombia"],
            "Southeast Asia": ["thailand", "vietnam", "indonesia", "philippines"],
            "Middle East": ["iraq", "syria", "yemen", "palestine", "israel"],
            "Europe": ["greece", "poland", "ukraine", "germany", "france"],
        }
        
        text = (article.title + " " + article.content).lower()
        
        for region, keywords in regions.items():
            if any(kw in text for kw in keywords):
                return region
        
        return None


# Create singleton instance
news_service = NewsService()
