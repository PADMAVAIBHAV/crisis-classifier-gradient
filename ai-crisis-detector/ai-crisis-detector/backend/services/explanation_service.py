"""
AI Explanation Service

This module generates human-readable explanations for detected crises.

Features:
- Integrates with DigitalOcean Gradient AI for LLM inference
- Generates contextual explanations for crisis alerts
- Provides possible causes and affected populations
- Suggests recommended actions
- Produces daily AI intelligence reports

The LLM generates explanations that help users understand:
- Why a crisis was detected
- What underlying factors contributed
- Geographic and demographic impacts
- Recommended response actions
"""

import logging
import time
import requests
from typing import Optional, List
from datetime import datetime
from backend.config import settings
from backend.models import (
    CrisisAlert, CrisisCategory, NewsArticle,
    CrisisTrend, AnomalyAlert
)

logger = logging.getLogger(__name__)


class ExplanationService:
    """
    Service for generating AI-powered explanations for crisis alerts.
    
    Uses LLMs running on DigitalOcean Gradient AI to provide contextual
    and understandable explanations for detected crises.
    """
    
    def __init__(self):
        """Initialize explanation service with LLM configuration."""
        self.llm_endpoint = settings.LLM_ENDPOINT
        self.llm_model = settings.LLM_MODEL
        self.gradient_api_token = settings.GRADIENT_API_TOKEN
        
        # Prompt templates for different explanation types
        self.alert_explanation_prompt = """
Given the following crisis detection:

Crisis Type: {crisis_type}
Location: {location}
Risk Score: {risk_score}
Confidence: {confidence}

Source Articles:
{articles}

Generate a brief, clear explanation (2-3 sentences) for:
1. Why this crisis was detected
2. What underlying factors may be contributing

Be specific and factual.
"""
        
        self.daily_report_prompt = """
Based on the following crisis trends and alerts from today:

Total Alerts: {total_alerts}
High-Risk Alerts: {critical_alerts}

Top Crisis Categories:
{top_categories}

Regional Breakdown:
{regional_data}

Generate a 3-4 sentence executive summary describing:
1. The overall crisis situation globally today
2. Most affected regions
3. Key crisis types detected
4. Notable trends or changes from yesterday

Be professional and concise.
"""
    
    def generate_alert_explanation(
        self,
        alert: CrisisAlert
    ) -> str:
        """
        Generate explanation for a crisis alert.
        
        Args:
            alert: CrisisAlert to explain
            
        Returns:
            Human-readable explanation string
        """
        try:
            # Prepare source articles summary
            articles_text = "\n".join([
                f"- {article.title} ({article.source})"
                for article in alert.source_articles[:3]
            ])
            
            # Build prompt
            prompt = self.alert_explanation_prompt.format(
                crisis_type=alert.crisis_type.value,
                location=f"{alert.location.region}, {alert.location.country}",
                risk_score=f"{alert.risk_score:.2%}",
                confidence=f"{alert.confidence:.2%}",
                articles=articles_text
            )
            
            # Call LLM via Gradient AI
            explanation = self._call_llm(prompt)
            
            if explanation:
                logger.info(f"Generated explanation for {alert.crisis_type.value}")
                return explanation
            else:
                # Fallback explanation
                return self._generate_fallback_explanation(alert)
            
        except Exception as e:
            logger.error(f"Error generating explanation: {str(e)}")
            return self._generate_fallback_explanation(alert)
    
    def generate_daily_report(
        self,
        total_alerts: int,
        critical_alerts: int,
        trends: List[CrisisTrend],
        regional_data: dict
    ) -> str:
        """
        Generate daily AI crisis intelligence report.
        
        Args:
            total_alerts: Total alerts generated today
            critical_alerts: Number of high-risk alerts
            trends: List of crisis trends
            regional_data: Regional breakdown of alerts
            
        Returns:
            Daily report summary
        """
        try:
            # Format trends
            top_categories = "\n".join([
                f"{trend.category.value}: {trend.mention_count} mentions "
                f"({trend.trend_direction})"
                for trend in sorted(
                    trends,
                    key=lambda t: t.mention_count,
                    reverse=True
                )[:5]
            ])
            
            # Format regional data
            regional_text = "\n".join([
                f"- {region}: {count} alerts"
                for region, count in sorted(
                    regional_data.items(),
                    key=lambda x: x[1],
                    reverse=True
                )[:5]
            ])
            
            # Build prompt
            prompt = self.daily_report_prompt.format(
                total_alerts=total_alerts,
                critical_alerts=critical_alerts,
                top_categories=top_categories,
                regional_data=regional_text
            )
            
            # Call LLM
            report = self._call_llm(prompt)
            
            if report:
                logger.info("Generated daily AI crisis report")
                return report
            else:
                return self._generate_fallback_report(
                    total_alerts, critical_alerts
                )
            
        except Exception as e:
            logger.error(f"Error generating report: {str(e)}")
            return self._generate_fallback_report(total_alerts, critical_alerts)
    
    def generate_recommended_actions(
        self,
        alert: CrisisAlert
    ) -> List[str]:
        """
        Generate recommended response actions for a crisis.
        
        Args:
            alert: CrisisAlert to generate actions for
            
        Returns:
            List of recommended actions (simplified)
        """
        actions = []
        
        # Basic context-aware recommendations
        if alert.crisis_type == CrisisCategory.NATURAL_DISASTER:
            actions = [
                "Activate emergency response protocols",
                "Issue evacuation warnings if necessary",
                "Ensure hospital and shelter capacity",
                "Deploy disaster relief teams"
            ]
        elif alert.crisis_type == CrisisCategory.DISEASE_OUTBREAK:
            actions = [
                "Alert public health authorities",
                "Increase testing and surveillance",
                "Prepare medical supply chains",
                "Communicate public health guidelines"
            ]
        elif alert.crisis_type == CrisisCategory.FOOD_CRISIS:
            actions = [
                "Activate food security assessments",
                "Mobilize food aid distributions",
                "Monitor agricultural outputs",
                "Coordinate with humanitarian organizations"
            ]
        elif alert.crisis_type == CrisisCategory.ECONOMIC_CRISIS:
            actions = [
                "Assess economic impact",
                "Coordinate fiscal responses",
                "Monitor currency stability",
                "Ensure financial system stability"
            ]
        elif alert.crisis_type == CrisisCategory.POLITICAL_UNREST:
            actions = [
                "Increase situational awareness",
                "Ensure security readiness",
                "Monitor diplomatic channels",
                "Prepare contingency plans"
            ]
        
        return actions
    
    def _call_llm(self, prompt: str) -> Optional[str]:
        """
        Call LLM via DigitalOcean Gradient AI endpoint.
        
        Args:
            prompt: Prompt to send to LLM
            
        Returns:
            LLM response or None if failed
        """
        if not self.llm_endpoint:
            logger.warning("LLM endpoint not configured")
            return None
        
        try:
            headers = {
                "Authorization": f"Bearer {self.gradient_api_token}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "prompt": prompt,
                "max_tokens": 200,
                "temperature": 0.7
            }
            
            response = requests.post(
                self.llm_endpoint,
                json=payload,
                headers=headers,
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            return result.get("generated_text", "").strip()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"LLM request failed: {str(e)}")
            return None
    
    def _generate_fallback_explanation(self, alert: CrisisAlert) -> str:
        """
        Generate fallback explanation when LLM is unavailable.
        
        Args:
            alert: Alert to explain
            
        Returns:
            Basic templated explanation
        """
        return (
            f"A {alert.crisis_type.value.replace('_', ' ').title()} has been "
            f"detected in {alert.location.region} based on analysis of {len(alert.source_articles)} "
            f"news source(s). Risk score: {alert.risk_score:.0%}."
        )
    
    def _generate_fallback_report(
        self,
        total_alerts: int,
        critical_alerts: int
    ) -> str:
        """
        Generate fallback daily report when LLM is unavailable.
        
        Args:
            total_alerts: Total alerts today
            critical_alerts: Critical alerts today
            
        Returns:
            Basic templated report
        """
        return (
            f"AI Global Crisis Report for {datetime.utcnow().strftime('%B %d, %Y')}: "
            f"Detected {total_alerts} crisis alerts globally, "
            f"with {critical_alerts} classified as high-risk."
        )


# Create singleton instance
explanation_service = ExplanationService()
