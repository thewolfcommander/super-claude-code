"""Session-related Pydantic models."""

from pydantic import BaseModel


class SessionCreate(BaseModel):
    project_dir: str
    model: str | None = None
    permission_mode: str | None = None
    system_prompt: str | None = None
    max_budget_usd: float | None = None
    display_name: str | None = None


class SessionFork(BaseModel):
    prompt: str | None = None
