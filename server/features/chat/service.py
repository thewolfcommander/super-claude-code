"""Chat service — orchestrates Claude SDK interactions."""

import logging
from datetime import datetime, timezone

from core.claude_manager import claude_manager
from core.session_store import session_store
from core.terminal_streamer import terminal_streamer
from features.config.router import _runtime_config
from models import SessionInfo

logger = logging.getLogger(__name__)


async def handle_chat_send(
    prompt: str,
    project_dir: str,
    session_id: str | None = None,
    model: str | None = None,
    permission_mode: str | None = None,
    system_prompt: str | None = None,
    allowed_tools: list[str] | None = None,
    max_turns: int | None = None,
    max_budget_usd: float | None = None,
):
    """Handle a chat send request. Creates a session if needed, then yields messages."""

    # Create a new session if none provided
    if not session_id:
        session_id = await claude_manager.create_session(
            project_dir=project_dir,
            model=model,
            permission_mode=permission_mode,
        )
        # Persist session metadata
        now = datetime.now(timezone.utc)
        await session_store.create(
            SessionInfo(
                session_id=session_id,
                project_dir=project_dir,
                model=model or "claude-sonnet-4-5-20250929",
                permission_mode=permission_mode or "acceptEdits",
                created_at=now,
                updated_at=now,
                display_name=prompt[:50],
            )
        )

        # Open a dedicated terminal window for this session (if enabled)
        if _runtime_config.get("open_terminal_on_session", True):
            logger.info(f"Opening terminal for new session {session_id}")
            await terminal_streamer.open_session(
                session_id, project_dir, model=model or "claude-sonnet-4-5-20250929"
            )

    # Write the user prompt to the terminal
    terminal_streamer.write_user_prompt(session_id, prompt)

    message = None
    async for message in claude_manager.send_message(
        session_id=session_id,
        prompt=prompt,
        system_prompt=system_prompt,
        allowed_tools=allowed_tools,
        max_turns=max_turns,
        max_budget_usd=max_budget_usd,
    ):
        terminal_streamer.write_message(session_id, message)
        yield message

    # Update session metadata after completion
    if message and message.get("type") == "chat.result":
        payload = message.get("payload", {})
        await session_store.update(
            session_id,
            total_cost_usd=payload.get("totalCostUsd", 0) or 0,
            total_turns=payload.get("numTurns", 0),
        )
