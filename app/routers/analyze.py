from fastapi import APIRouter, Depends, HTTPException, status, Path
from fastapi.responses import JSONResponse
from app.auth.jwt_handler import get_current_user
from app.middleware.rate_limiter import check_rate_limit
from app.services.search import search_sector_data, format_search_results
from app.services.mistral import analyze_sector
from app.services.report import build_report_metadata, build_error_report, validate_sector
from app.storage.session_store import session_store
import logging

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Trade Analysis"])


@router.get(
    "/analyze/{sector}",
    summary="Analyze trade opportunities for a sector",
    description="""
Analyzes current trade opportunities for a specific sector in India.

**How it works:**
1. Searches the web for latest sector news and data
2. Uses Mistral AI to analyze the information  
3. Returns a structured markdown report

**Example sectors:** pharmaceuticals, technology, agriculture, textiles,
automotive, chemicals, electronics, steel, gems, renewable energy

**Rate limit:** 5 requests/minute, 50 requests/day per user
    """,
    responses={
        200: {"description": "Successful analysis report"},
        401: {"description": "Invalid or missing JWT token"},
        422: {"description": "Invalid sector name"},
        429: {"description": "Rate limit exceeded"},
        500: {"description": "Analysis failed"},
    },
)
async def analyze_trade_opportunities(
    sector: str = Path(
        ...,
        min_length=2,
        max_length=100,
        description="Sector name e.g. pharmaceuticals, technology, agriculture",
        example="pharmaceuticals",
    ),
    current_user: dict = Depends(get_current_user),
):
    user_id = current_user["username"]

    # ── Rate limit check ──────────────────────────────────────────────────────
    check_rate_limit(user_id)

    # ── Input validation ──────────────────────────────────────────────────────
    is_valid, error_msg = validate_sector(sector)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=error_msg,
        )

    sector_clean = sector.strip().lower()
    logger.info(f"Analysis requested — user: {user_id}, sector: {sector_clean}")

    # ── Web search ────────────────────────────────────────────────────────────
    search_results = []
    try:
        search_results = await search_sector_data(sector_clean, max_results=10)
        logger.info(f"Search complete — {len(search_results)} results for {sector_clean}")
    except Exception as e:
        logger.warning(f"Search failed for {sector_clean}: {e}")

    formatted_data = format_search_results(search_results)

    # ── Mistral AI analysis ───────────────────────────────────────────────────
    try:
        report = await analyze_sector(sector_clean, formatted_data)
    except RuntimeError as e:
        logger.error(f"Analysis failed for {sector_clean}: {e}")
        fallback = build_error_report(sector_clean, str(e))
        return JSONResponse(
            status_code=200,
            content={
                "sector": sector.title(),
                "report": fallback,
                "warning": "AI analysis failed. Showing fallback report.",
                "metadata": {"sources_analyzed": 0, "model_used": "fallback"},
            },
        )

    # ── Build response ────────────────────────────────────────────────────────
    response_data = build_report_metadata(sector_clean, search_results, report)
    session_store.record_analysis(user_id, sector_clean, len(report))

    logger.info(f"Analysis complete — user: {user_id}, sector: {sector_clean}, length: {len(report)}")
    return JSONResponse(status_code=200, content=response_data)


@router.get(
    "/sectors",
    summary="List supported sectors",
    description="Returns a list of well-supported sectors for best analysis results.",
)
async def list_sectors(current_user: dict = Depends(get_current_user)):
    return {
        "message": "These sectors give the best analysis results. Other sectors are also accepted.",
        "well_supported_sectors": [
            "pharmaceuticals", "technology", "agriculture", "textiles",
            "automotive", "chemicals", "electronics", "steel",
            "gems", "renewable energy", "food processing", "defence",
            "logistics", "banking", "healthcare",
        ],
        "usage": "GET /analyze/{sector} with your JWT token",
    }


@router.get(
    "/session/info",
    summary="Get your session usage info",
    description="Returns your API usage statistics for the current session.",
)
async def session_info(current_user: dict = Depends(get_current_user)):
    return session_store.get_session_info(current_user["username"])
