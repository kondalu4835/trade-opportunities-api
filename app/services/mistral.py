from mistralai import Mistral
from app.config import get_settings
import logging

logger = logging.getLogger(__name__)
settings = get_settings()


def get_mistral_client() -> Mistral:
    """Initialize and return Mistral client."""
    if not settings.MISTRAL_API_KEY:
        raise ValueError("MISTRAL_API_KEY is not set in environment variables.")
    return Mistral(api_key=settings.MISTRAL_API_KEY)


def build_analysis_prompt(sector: str, search_data: str) -> str:
    return f"""You are a senior trade analyst specializing in Indian markets.
Your task is to analyze the provided market data and generate a comprehensive 
trade opportunities report for the **{sector.title()}** sector in India.

## Market Research Data:
{search_data}

## Instructions:
Based on the above data, generate a detailed markdown report with the structure below.
Be specific, data-driven, and actionable. Focus on India's trade opportunities.

---

# 🇮🇳 India Trade Opportunities Report: {sector.title()} Sector

## 📊 Executive Summary
(2-3 sentences summarizing the key opportunity and market position)

## 🌍 Current Market Overview
- Market size and growth rate
- India's current position globally
- Key trading partners (import and export)
- Recent trends (last 6-12 months)

## 🚀 Top Trade Opportunities
List the top 3-5 specific trade opportunities with:
- Opportunity name
- Why it exists
- Estimated market potential
- Target markets/countries

## 📈 Export Potential
- Top export products/services
- Target countries and why
- Competitive advantages India has
- Current export figures if available

## 📥 Import Opportunities
- Key imports needed
- Supplier countries
- Cost/quality advantages

## 🏛️ Government Policies & Schemes
- Relevant government initiatives (PLI, Make in India, etc.)
- Export incentives
- FDI policies
- Recent policy changes

## ⚠️ Risks & Challenges
- Market risks
- Regulatory challenges
- Competition from other countries
- Supply chain issues

## 💡 Strategic Recommendations
- Top 3 actionable recommendations for traders/investors
- Short-term (0-6 months) actions
- Long-term (1-3 years) strategy

## 📌 Key Contacts & Resources
- Relevant Indian government bodies (DGFT, FIEO, etc.)
- Industry associations
- Useful portals/websites

---
*Report generated using real-time market data and Mistral AI analysis.*
*Sector: {sector.title()} | Market: India*
"""


async def analyze_sector(sector: str, search_data: str) -> str:
    """Use Mistral to analyze sector data and generate markdown report."""
    try:
        client = get_mistral_client()
        prompt = build_analysis_prompt(sector, search_data)

        response = client.chat.complete(
            model=settings.MISTRAL_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a senior trade analyst specializing in Indian markets. "
                        "Always respond with well-structured markdown reports. "
                        "Be specific, factual, and actionable."
                    ),
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            temperature=0.4,
            max_tokens=4096,
        )

        report = response.choices[0].message.content
        logger.info(f"Mistral analysis completed for sector: {sector} ({len(report)} chars)")
        return report

    except Exception as e:
        logger.error(f"Mistral analysis failed for {sector}: {e}")
        raise RuntimeError(f"AI analysis failed: {str(e)}")
