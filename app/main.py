from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
import time

from app.config import get_settings
from app.routers import auth, analyze
from app.storage.session_store import session_store

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION} starting...")
    if not settings.MISTRAL_API_KEY:
        logger.warning("⚠️  MISTRAL_API_KEY not set — AI analysis will fail!")
    else:
        logger.info("✅ Mistral API key loaded")
    yield
    logger.info("👋 Server shutting down")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
## 🇮🇳 India Trade Opportunities API

Analyze market data and get AI-powered trade opportunity insights for specific sectors in India.

### Quick Start
1. **Get credentials**: `GET /auth/demo-credentials`
2. **Login**: `POST /auth/login` → get JWT token
3. **Analyze**: `GET /analyze/{sector}` with `Authorization: Bearer <token>`

### Features
- 🔍 Real-time web search for sector data
- 🤖 Mistral AI-powered analysis
- 🔒 JWT authentication
- ⚡ Rate limiting (5/min, 50/day per user)
- 📊 Session tracking
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_process_time(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = round((time.time() - start) * 1000, 2)
    response.headers["X-Process-Time-Ms"] = str(duration)
    return response


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error on {request.url}: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred. Please try again."},
    )


app.include_router(auth.router)
app.include_router(analyze.router)


@app.get("/", tags=["Health"], summary="API root")
async def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
        "quick_start": {
            "step_1": "GET /auth/demo-credentials",
            "step_2": "POST /auth/login",
            "step_3": "GET /analyze/{sector}",
        },
    }


@app.get("/health", tags=["Health"], summary="Health check")
async def health():
    return {
        "status": "healthy",
        "mistral_configured": bool(settings.MISTRAL_API_KEY),
        "model": settings.MISTRAL_MODEL,
        "rate_limit": f"{settings.RATE_LIMIT_PER_MINUTE}/min, {settings.RATE_LIMIT_PER_DAY}/day",
    }


@app.get("/admin/stats", tags=["Admin"], summary="API usage statistics")
async def admin_stats():
    return session_store.get_all_stats()
