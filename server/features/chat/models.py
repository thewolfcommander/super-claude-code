"""Chat-related Pydantic models."""

from pydantic import BaseModel


class ChatSendPayload(BaseModel):
    prompt: str
    session_id: str | None = None
    project_dir: str | None = None
    model: str | None = None
    permission_mode: str | None = None
    system_prompt: str | None = None
    allowed_tools: list[str] | None = None
    max_turns: int | None = None
    max_budget_usd: float | None = None


class SessionResumePayload(BaseModel):
    session_id: str
    prompt: str
    fork_session: bool = False


class ChatInterruptPayload(BaseModel):
    session_id: str
