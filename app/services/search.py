from duckduckgo_search import DDGS
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

# Valid India sectors with search keywords
VALID_SECTORS = {
    "pharmaceuticals": "India pharmaceuticals pharma trade export import market 2025",
    "technology": "India technology IT software export trade opportunities 2025",
    "agriculture": "India agriculture agri export trade market opportunities 2025",
    "textiles": "India textiles garments export trade opportunities 2025",
    "automotive": "India automotive automobile export trade market 2025",
    "chemicals": "India chemicals petrochemicals export trade opportunities 2025",
    "electronics": "India electronics semiconductor export trade 2025",
    "steel": "India steel iron metal export trade market opportunities 2025",
    "gems": "India gems jewellery diamond export trade market 2025",
    "renewable energy": "India renewable energy solar wind trade investment 2025",
    "food processing": "India food processing FMCG export trade opportunities 2025",
    "defence": "India defence aerospace export trade manufacturing 2025",
    "logistics": "India logistics supply chain trade infrastructure 2025",
    "banking": "India banking finance fintech trade investment 2025",
    "healthcare": "India healthcare medical devices export trade 2025",
}


def get_sector_keywords(sector: str) -> str:
    """Get optimized search keywords for a sector."""
    sector_lower = sector.lower().strip()
    for key, keywords in VALID_SECTORS.items():
        if key in sector_lower or sector_lower in key:
            return keywords
    # Generic fallback for unknown sectors
    return f"India {sector} trade export import market opportunities 2025"


async def search_sector_data(sector: str, max_results: int = 10) -> List[Dict]:
    """Search DuckDuckGo for sector-specific India trade data."""
    results = []
    keywords = get_sector_keywords(sector)

    queries = [
        keywords,
        f"India {sector} export growth opportunities challenges 2025",
        f"{sector} India government policy FDI trade 2025",
    ]

    try:
        with DDGS() as ddgs:
            for query in queries:
                try:
                    search_results = list(ddgs.text(
                        query,
                        region="in-en",
                        max_results=max_results // len(queries) + 2,
                    ))
                    for r in search_results:
                        results.append({
                            "title": r.get("title", ""),
                            "snippet": r.get("body", ""),
                            "url": r.get("href", ""),
                            "query": query,
                        })
                except Exception as e:
                    logger.warning(f"Query failed: {query} — {e}")
                    continue

        # Deduplicate by URL
        seen = set()
        unique = []
        for r in results:
            if r["url"] not in seen:
                seen.add(r["url"])
                unique.append(r)

        logger.info(f"Found {len(unique)} results for sector: {sector}")
        return unique[:max_results]

    except Exception as e:
        logger.error(f"Search failed for sector {sector}: {e}")
        return []


def format_search_results(results: List[Dict]) -> str:
    """Format search results into a readable string for Gemini."""
    if not results:
        return "No recent search data available."

    formatted = []
    for i, r in enumerate(results, 1):
        formatted.append(
            f"[Source {i}] {r['title']}\n"
            f"URL: {r['url']}\n"
            f"Summary: {r['snippet']}\n"
        )
    return "\n---\n".join(formatted)
