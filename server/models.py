"""Shared Pydantic models used across features."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel


class PermissionMode(str, Enum):
    DEFAULT = "default"
    PLAN = "plan"
    ACCEPT_EDITS = "acceptEdits"
    BYPASS = "bypassPermissions"


class ModelOption(str, Enum):
    OPUS = "claude-opus-4-6"
    SONNET = "claude-sonnet-4-5-20250929"
    HAIKU = "claude-haiku-4-5-20251001"


class SessionInfo(BaseModel):
    session_id: str
    project_dir: str
    model: str = ModelOption.SONNET
    permission_mode: str = PermissionMode.ACCEPT_EDITS
    created_at: datetime
    updated_at: datetime
    total_cost_usd: float = 0.0
    total_turns: int = 0
    display_name: str = ""
    is_active: bool = False


class UsageInfo(BaseModel):
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0


class ChatResult(BaseModel):
    subtype: str
    duration_ms: float = 0
    is_error: bool = False
    num_turns: int = 0
    total_cost_usd: float | None = None
    usage: UsageInfo | None = None
    result: str | None = None


class CliStatus(BaseModel):
    installed: bool = False
    path: str | None = None
    version: str | None = None
    cli_name: str | None = None
    authenticated: bool = False
    account: str | None = None


class HealthResponse(BaseModel):
    status: str = "ok"
    app_name: str
    version: str
    environment: str
    cli: CliStatus
