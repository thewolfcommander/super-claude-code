"""REST endpoints for deployment triggers."""

import asyncio
import logging
import uuid

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

logger = logging.getLogger(__name__)

router = APIRouter()

# In-memory deploy tracking
_deploys: dict[str, dict] = {}


class DeployRequest(BaseModel):
    project_dir: str
    target: str | None = None
    command: str | None = None


@router.post("/trigger")
async def trigger_deploy(data: DeployRequest):
    deploy_id = str(uuid.uuid4())[:8]
    command = data.command or "npm run deploy"

    _deploys[deploy_id] = {
        "status": "running",
        "logs": [],
        "project_dir": data.project_dir,
        "command": command,
    }

    # Run deploy command in background
    asyncio.create_task(_run_deploy(deploy_id, data.project_dir, command))

    return {"deployId": deploy_id, "status": "started"}


@router.get("/{deploy_id}/status")
async def deploy_status(deploy_id: str):
    deploy = _deploys.get(deploy_id)
    if not deploy:
        raise HTTPException(status_code=404, detail="Deploy not found")
    return {
        "status": deploy["status"],
        "logs": deploy["logs"],
        "command": deploy["command"],
    }


async def _run_deploy(deploy_id: str, project_dir: str, command: str):
    try:
        proc = await asyncio.create_subprocess_shell(
            command,
            cwd=project_dir,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )

        async for line in proc.stdout:
            decoded = line.decode().rstrip()
            _deploys[deploy_id]["logs"].append(decoded)

        await proc.wait()
        _deploys[deploy_id]["status"] = "success" if proc.returncode == 0 else "failed"
    except Exception as e:
        _deploys[deploy_id]["status"] = "failed"
        _deploys[deploy_id]["logs"].append(f"Error: {str(e)}")
