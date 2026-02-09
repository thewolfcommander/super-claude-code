"""REST endpoints for session management."""

import logging
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Query

from core.claude_manager import claude_manager
from core.session_store import session_store
from core.terminal_streamer import terminal_streamer
from exceptions import SessionNotFoundError
from features.config.router import _runtime_config
from features.sessions.models import SessionCreate, SessionFork
from models import SessionInfo

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("")
async def list_sessions(limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0)):
    sessions = await session_store.list_all(limit=limit, offset=offset)
    total = await session_store.count()
    return {"sessions": sessions, "total": total}


@router.post("")
async def create_session(data: SessionCreate):
    session_id = await claude_manager.create_session(
        project_dir=data.project_dir,
        model=data.model,
        permission_mode=data.permission_mode,
    )
    now = datetime.now(timezone.utc)
    session = SessionInfo(
        session_id=session_id,
        project_dir=data.project_dir,
        model=data.model or "claude-sonnet-4-5-20250929",
        permission_mode=data.permission_mode or "acceptEdits",
        created_at=now,
        updated_at=now,
        display_name=data.display_name or "",
    )
    await session_store.create(session)

    # Open a dedicated terminal window for this session (if enabled)
    if _runtime_config.get("open_terminal_on_session", True):
        await terminal_streamer.open_session(
            session_id, data.project_dir, model=data.model or "claude-sonnet-4-5-20250929"
        )

    return {"sessionId": session_id, "status": "created"}


@router.get("/{session_id}")
async def get_session(session_id: str):
    session = await session_store.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    # Add active status from claude_manager
    active = claude_manager.get_session(session_id)
    session.is_active = active is not None and active.is_running
    return session


@router.delete("/{session_id}")
async def delete_session(session_id: str):
    session = await session_store.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    await session_store.delete(session_id)
    return {"status": "deleted"}


@router.post("/{session_id}/fork")
async def fork_session(session_id: str, data: SessionFork):
    original = await session_store.get(session_id)
    if not original:
        raise HTTPException(status_code=404, detail="Session not found")

    new_session_id = await claude_manager.create_session(
        project_dir=original.project_dir,
        model=original.model,
        permission_mode=original.permission_mode,
    )
    now = datetime.now(timezone.utc)
    new_session = SessionInfo(
        session_id=new_session_id,
        project_dir=original.project_dir,
        model=original.model,
        permission_mode=original.permission_mode,
        created_at=now,
        updated_at=now,
        display_name=f"Fork of {original.display_name or original.session_id[:8]}",
    )
    await session_store.create(new_session)
    return {"newSessionId": new_session_id, "status": "forked"}


@router.post("/{session_id}/terminal")
async def open_terminal(session_id: str):
    """Open (or reopen) a macOS Terminal window for a session."""
    session = await session_store.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    await terminal_streamer.open_session(
        session_id, session.project_dir, model=session.model
    )
    return {"status": "opened", "sessionId": session_id}
