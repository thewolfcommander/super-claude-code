"""FastAPI application entry point for Claude Code Dashboard."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import settings
from exceptions import DashboardException
from models import HealthResponse

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper()),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")

    from core.session_store import session_store
    await session_store.initialize()

    yield

    # Shutdown
    from core.claude_manager import claude_manager
    await claude_manager.shutdown()
    await session_store.close()
    logger.info("Shutdown complete")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handler
@app.exception_handler(DashboardException)
async def dashboard_exception_handler(request: Request, exc: DashboardException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"code": exc.code, "message": exc.message}},
    )


# Health check
@app.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(
        app_name=settings.app_name,
        version=settings.app_version,
        environment=settings.environment,
    )


@app.get("/")
async def root():
    return {"name": settings.app_name, "version": settings.app_version, "status": "running"}


# Register feature routers
from features.chat.router import router as chat_router  # noqa: E402
from features.sessions.router import router as sessions_router  # noqa: E402
from features.projects.router import router as projects_router  # noqa: E402
from features.git.router import router as git_router  # noqa: E402
from features.config.router import router as config_router  # noqa: E402
from features.deploy.router import router as deploy_router  # noqa: E402

app.include_router(chat_router)
app.include_router(sessions_router, prefix="/api/v1/sessions", tags=["sessions"])
app.include_router(projects_router, prefix="/api/v1/projects", tags=["projects"])
app.include_router(git_router, prefix="/api/v1/git", tags=["git"])
app.include_router(config_router, prefix="/api/v1/config", tags=["config"])
app.include_router(deploy_router, prefix="/api/v1/deploy", tags=["deploy"])
