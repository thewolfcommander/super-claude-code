"""REST endpoints for managing the embedded code-server (VS Code)."""

import os

from fastapi import APIRouter
from pydantic import BaseModel

from core.code_server_manager import code_server_manager
from exceptions import ProjectDirectoryError

router = APIRouter()


class CodeServerStartRequest(BaseModel):
    project_dir: str


@router.get("/status")
async def code_server_status():
    """Return current code-server status."""
    return code_server_manager.status()


@router.post("/start")
async def start_code_server(data: CodeServerStartRequest):
    """Start code-server for the given project directory."""
    if not os.path.isdir(data.project_dir):
        raise ProjectDirectoryError(data.project_dir, "not a valid directory")
    return await code_server_manager.start(data.project_dir)


@router.post("/stop")
async def stop_code_server():
    """Stop code-server."""
    return await code_server_manager.stop()


@router.post("/restart")
async def restart_code_server(data: CodeServerStartRequest):
    """Restart code-server with a new project directory."""
    if not os.path.isdir(data.project_dir):
        raise ProjectDirectoryError(data.project_dir, "not a valid directory")
    return await code_server_manager.restart(data.project_dir)
