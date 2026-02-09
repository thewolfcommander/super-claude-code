"""REST endpoints for configuration management."""

import json
import logging
from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel

from config import settings
from models import ModelOption, PermissionMode

logger = logging.getLogger(__name__)

router = APIRouter()

CONFIG_FILE = Path(settings.session_data_dir) / "config.json"


class ConfigResponse(BaseModel):
    model: str
    permission_mode: str
    max_budget_usd: float
    allowed_tools: list[str]
    system_prompt: str
    mcp_servers: dict
    open_terminal_on_session: bool


class ConfigUpdate(BaseModel):
    model: str | None = None
    permission_mode: str | None = None
    max_budget_usd: float | None = None
    allowed_tools: list[str] | None = None
    system_prompt: str | None = None
    mcp_servers: dict | None = None
    open_terminal_on_session: bool | None = None


_DEFAULTS = {
    "model": settings.default_model,
    "permission_mode": settings.default_permission_mode,
    "max_budget_usd": settings.max_budget_usd,
    "allowed_tools": [],
    "system_prompt": "",
    "mcp_servers": {},
    "open_terminal_on_session": True,
}


def _load_config() -> dict:
    """Load config from disk, falling back to defaults for missing keys."""
    config = dict(_DEFAULTS)
    if CONFIG_FILE.exists():
        try:
            stored = json.loads(CONFIG_FILE.read_text())
            for key in _DEFAULTS:
                if key in stored:
                    config[key] = stored[key]
        except Exception as e:
            logger.warning(f"Could not read config file: {e}")
    return config


def _save_config(config: dict) -> None:
    """Persist config to disk."""
    try:
        CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
        CONFIG_FILE.write_text(json.dumps(config, indent=2))
    except Exception as e:
        logger.warning(f"Could not write config file: {e}")


# Load saved config on module import
_runtime_config = _load_config()


@router.get("")
async def get_config():
    return ConfigResponse(**_runtime_config)


@router.put("")
async def update_config(data: ConfigUpdate):
    for key, value in data.model_dump(exclude_none=True).items():
        _runtime_config[key] = value
    _save_config(_runtime_config)
    return {"status": "updated", "config": ConfigResponse(**_runtime_config)}


@router.get("/models")
async def list_models():
    return {
        "models": [
            {"id": ModelOption.OPUS, "name": "Claude Opus 4.6", "description": "Most capable"},
            {"id": ModelOption.SONNET, "name": "Claude Sonnet 4.5", "description": "Balanced"},
            {"id": ModelOption.HAIKU, "name": "Claude Haiku 4.5", "description": "Fast & light"},
        ]
    }


@router.get("/tools")
async def list_tools():
    return {
        "tools": [
            {"name": "Bash", "description": "Execute shell commands"},
            {"name": "Read", "description": "Read file contents"},
            {"name": "Write", "description": "Write file contents"},
            {"name": "Edit", "description": "Edit file contents"},
            {"name": "Glob", "description": "Find files by pattern"},
            {"name": "Grep", "description": "Search file contents"},
            {"name": "Task", "description": "Launch subagents"},
            {"name": "WebFetch", "description": "Fetch web content"},
            {"name": "WebSearch", "description": "Search the web"},
            {"name": "NotebookEdit", "description": "Edit Jupyter notebooks"},
        ]
    }
