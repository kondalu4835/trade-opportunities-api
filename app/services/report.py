from datetime import datetime
from typing import List, Dict


def build_report_metadata(sector: str, sources: List[Dict], report: str) -> dict:
    """Build metadata wrapper around the generated report."""
    return {
        "sector": sector.title(),
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "report": report,
        "metadata": {
            "sources_analyzed": len(sources),
            "report_length": len(report),
            "word_count": len(report.split()),
            "model_used": "Google Gemini",
            "market": "India",
        },
        "sources": [
            {"title": s["title"], "url": s["url"]}
            for s in sources[:5]  # Top 5 sources only
        ],
    }


def build_error_report(sector: str, error: str) -> str:
    """Generate a fallback markdown report when data collection fails."""
    return f"""# 🇮🇳 India Trade Opportunities: {sector.title()}

> ⚠️ **Note:** Real-time data could not be fetched. This is a general overview.

## Market Overview
The {sector.title()} sector is one of India's key economic areas with significant 
trade potential both for exports and imports.

## General Opportunities
- Growing domestic market demand
- Government support through various schemes
- Competitive labor costs
- Improving infrastructure

## Recommended Next Steps
1. Visit **DGFT portal**: https://www.dgft.gov.in
2. Check **India Trade Portal**: https://www.indiantradeportal.in
3. Contact **FIEO**: https://www.fieo.org

*Error details: {error}*
*Please try again later for a full AI-powered analysis.*
"""


def validate_sector(sector: str) -> tuple[bool, str]:
    """Validate sector name input."""
    if not sector or not sector.strip():
        return False, "Sector name cannot be empty."

    if len(sector) < 2:
        return False, "Sector name too short. Minimum 2 characters."

    if len(sector) > 100:
        return False, "Sector name too long. Maximum 100 characters."

    # Only allow letters, spaces, hyphens
    import re
    if not re.match(r"^[a-zA-Z\s\-]+$", sector):
        return False, "Sector name can only contain letters, spaces, and hyphens."

    return True, ""
