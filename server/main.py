"""FastAPI application entry point for Claude Code Dashboard."""

import asyncio
import logging
import re
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import settings
from exceptions import DashboardException
from models import CliStatus, HealthResponse

logger = logging.getLogger(__name__)

# Cached CLI status — refreshed on startup and via endpoint
_cli_status = CliStatus()


async def detect_cli() -> CliStatus:
    """Detect the local claude CLI binary and check auth status."""
    cli_path = settings.resolve_cli_path()
    if not cli_path:
        return CliStatus(installed=False)

    status = CliStatus(installed=True, path=cli_path)

    # Get version — output is e.g. "2.1.37 (Claude Code)"
    try:
        proc = await asyncio.create_subprocess_exec(
            cli_path, "--version",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=10)
        if proc.returncode == 0:
            raw = stdout.decode().strip()
            # Parse "2.1.37 (Claude Code)" into version + cli_name
            match = re.match(r"^([\d.]+)\s*\((.+)\)$", raw)
            if match:
                status.version = match.group(1)
                status.cli_name = match.group(2)
            else:
                status.version = raw
    except Exception as e:
        logger.warning(f"Could not get claude CLI version: {e}")

    # Check authentication by running a quick probe with the cheapest model
    try:
        proc = await asyncio.create_subprocess_exec(
            cli_path, "-p", "respond with only the word OK", "--max-turns", "1",
            "--output-format", "json",
            "--model", "claude-haiku-4-5-20251001",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=30)
        if proc.returncode == 0:
            status.authenticated = True
            status.account = "Claude Code subscription"
        else:
            err_text = stderr.decode().strip()
            if "not logged in" in err_text.lower() or "auth" in err_text.lower():
                status.authenticated = False
            else:
                # CLI ran but may have failed for other reasons — still consider it authenticated
                status.authenticated = True
                status.account = "Claude Code subscription"
    except asyncio.TimeoutError:
        # Timeout likely means it's trying to run — consider it installed but status unknown
        status.authenticated = True
        status.account = "Claude Code subscription (probe timed out)"
    except Exception as e:
        logger.warning(f"Could not verify claude CLI auth: {e}")

    return status


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _cli_status

    # Startup
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper()),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")

    from core.session_store import session_store
    await session_store.initialize()

    # Detect local claude CLI
    _cli_status = await detect_cli()
    if _cli_status.installed:
        logger.info(
            f"Claude CLI found: {_cli_status.path} "
            f"(version: {_cli_status.version}, auth: {_cli_status.authenticated})"
        )
    else:
        logger.warning(
            "Claude CLI not found! Install it with: npm install -g @anthropic-ai/claude-code\n"
            "Or set CLAUDE_CLI_PATH in .env to the path of your claude binary."
        )

    # Detect and auto-start code-server
    from core.code_server_manager import code_server_manager
    await code_server_manager.detect()
    cs_status = code_server_manager.status()
    if cs_status["installed"]:
        logger.info(f"code-server found: {cs_status['path']} (version: {cs_status['version']})")
        if settings.code_server_auto_start:
            # Resolve project dir: last used → most recent session → project root
            auto_dir = code_server_manager.get_last_project_dir()
            if not auto_dir:
                try:
                    sessions = await session_store.list_all(limit=1)
                    if sessions:
                        auto_dir = sessions[0].project_dir
                except Exception:
                    pass
            if not auto_dir:
                import pathlib
                auto_dir = str(pathlib.Path(__file__).resolve().parent.parent)
            try:
                await code_server_manager.start(auto_dir)
                logger.info(f"code-server auto-started for {auto_dir}")
            except Exception as e:
                logger.warning(f"code-server auto-start failed: {e}")
    else:
        logger.info("code-server not found. Install: https://coder.com/docs/install")

    yield

    # Shutdown
    await code_server_manager.stop()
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
        cli=_cli_status,
    )


@app.get("/")
async def root():
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "cli_installed": _cli_status.installed,
        "cli_authenticated": _cli_status.authenticated,
    }


# CLI status endpoint
@app.get("/api/v1/cli/status", response_model=CliStatus)
async def cli_status():
    return _cli_status


@app.post("/api/v1/cli/refresh", response_model=CliStatus)
async def cli_refresh():
    """Re-detect the claude CLI (e.g. after user logs in)."""
    global _cli_status
    _cli_status = await detect_cli()
    return _cli_status


# Register feature routers
from features.chat.router import router as chat_router  # noqa: E402
from features.sessions.router import router as sessions_router  # noqa: E402
from features.projects.router import router as projects_router  # noqa: E402
from features.git.router import router as git_router  # noqa: E402
from features.config.router import router as config_router  # noqa: E402
from features.deploy.router import router as deploy_router  # noqa: E402
from features.commands.router import router as commands_router  # noqa: E402
from features.code_server.router import router as code_server_router  # noqa: E402
from features.skills.router import router as skills_router  # noqa: E402
from features.agents.router import router as agents_router  # noqa: E402
from features.plugins.router import router as plugins_router  # noqa: E402

app.include_router(chat_router)
app.include_router(sessions_router, prefix="/api/v1/sessions", tags=["sessions"])
app.include_router(projects_router, prefix="/api/v1/projects", tags=["projects"])
app.include_router(git_router, prefix="/api/v1/git", tags=["git"])
app.include_router(config_router, prefix="/api/v1/config", tags=["config"])
app.include_router(deploy_router, prefix="/api/v1/deploy", tags=["deploy"])
app.include_router(commands_router, prefix="/api/v1/commands", tags=["commands"])
app.include_router(code_server_router, prefix="/api/v1/code-server", tags=["code-server"])
app.include_router(skills_router, prefix="/api/v1/skills", tags=["skills"])
app.include_router(agents_router, prefix="/api/v1/agents", tags=["agents"])
app.include_router(plugins_router, prefix="/api/v1/plugins", tags=["plugins"])
