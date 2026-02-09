"""Claude Agent SDK wrapper — manages active sessions and message streaming."""

import asyncio
import logging
import uuid
from datetime import datetime, timezone

from claude_code_sdk import ClaudeCodeOptions, query
from claude_code_sdk.types import (
    AssistantMessage,
    ResultMessage,
    SystemMessage,
    TextBlock,
    ThinkingBlock,
    ToolResultBlock,
    ToolUseBlock,
)

from config import settings
from exceptions import ClaudeSDKError, SessionNotFoundError

logger = logging.getLogger(__name__)


class ActiveSession:
    """Tracks an active Claude Code session."""

    def __init__(self, session_id: str, project_dir: str, model: str, permission_mode: str):
        self.session_id = session_id
        self.project_dir = project_dir
        self.model = model
        self.permission_mode = permission_mode
        self.is_running = False
        self.created_at = datetime.now(timezone.utc)
        self._cancel_event = asyncio.Event()

    def request_cancel(self):
        self._cancel_event.set()

    @property
    def should_cancel(self) -> bool:
        return self._cancel_event.is_set()

    def reset_cancel(self):
        self._cancel_event.clear()


class ClaudeManager:
    """Manages Claude Code SDK sessions."""

    def __init__(self):
        self._sessions: dict[str, ActiveSession] = {}

    async def create_session(
        self,
        project_dir: str,
        model: str | None = None,
        permission_mode: str | None = None,
    ) -> str:
        session_id = str(uuid.uuid4())
        session = ActiveSession(
            session_id=session_id,
            project_dir=project_dir,
            model=model or settings.default_model,
            permission_mode=permission_mode or settings.default_permission_mode,
        )
        self._sessions[session_id] = session
        logger.info(f"Created session {session_id} for {project_dir}")
        return session_id

    async def send_message(
        self,
        session_id: str,
        prompt: str,
        system_prompt: str | None = None,
        allowed_tools: list[str] | None = None,
        max_turns: int | None = None,
        max_budget_usd: float | None = None,
    ):
        """Send a message and yield translated response messages."""
        session = self._sessions.get(session_id)
        if not session:
            raise SessionNotFoundError(session_id)

        session.is_running = True
        session.reset_cancel()

        try:
            options = ClaudeCodeOptions(
                model=session.model,
                cwd=session.project_dir,
                permission_mode=session.permission_mode,
                system_prompt=system_prompt if system_prompt else None,
                allowed_tools=allowed_tools or [],
                max_turns=max_turns,
            )

            async for message in query(prompt=prompt, options=options):
                if session.should_cancel:
                    logger.info(f"Session {session_id} cancelled")
                    break

                for translated in self._translate_message(message, session_id):
                    yield translated

        except Exception as e:
            logger.error(f"Claude SDK error in session {session_id}: {e}")
            yield {
                "type": "error",
                "payload": {"code": "CLAUDE_SDK_ERROR", "message": str(e)},
                "sessionId": session_id,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        finally:
            session.is_running = False

    async def resume_session(
        self,
        session_id: str,
        prompt: str,
        fork: bool = False,
    ):
        """Resume or fork an existing session."""
        session = self._sessions.get(session_id)
        if not session:
            raise SessionNotFoundError(session_id)

        session.is_running = True
        session.reset_cancel()

        try:
            options = ClaudeCodeOptions(
                model=session.model,
                cwd=session.project_dir,
                permission_mode=session.permission_mode,
                resume=session_id if not fork else None,
            )

            async for message in query(prompt=prompt, options=options):
                if session.should_cancel:
                    break

                for translated in self._translate_message(message, session_id):
                    yield translated

        except Exception as e:
            logger.error(f"Resume error for session {session_id}: {e}")
            yield {
                "type": "error",
                "payload": {"code": "CLAUDE_SDK_ERROR", "message": str(e)},
                "sessionId": session_id,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        finally:
            session.is_running = False

    def interrupt_session(self, session_id: str) -> bool:
        session = self._sessions.get(session_id)
        if session and session.is_running:
            session.request_cancel()
            return True
        return False

    async def shutdown(self) -> None:
        for session_id, session in self._sessions.items():
            if session.is_running:
                session.request_cancel()
        self._sessions.clear()
        logger.info("Claude manager shutdown complete")

    def get_session(self, session_id: str) -> ActiveSession | None:
        return self._sessions.get(session_id)

    def list_active_sessions(self) -> list[dict]:
        return [
            {
                "session_id": s.session_id,
                "project_dir": s.project_dir,
                "model": s.model,
                "is_running": s.is_running,
                "created_at": s.created_at.isoformat(),
            }
            for s in self._sessions.values()
        ]

    def _translate_message(self, message, session_id: str) -> list[dict]:
        """Translate Claude SDK message types to our WebSocket JSON protocol.

        An AssistantMessage contains a list of content blocks (text, thinking,
        tool_use, tool_result), so we yield one WS message per block.
        """
        timestamp = datetime.now(timezone.utc).isoformat()
        base = {"sessionId": session_id, "timestamp": timestamp}
        results = []

        if isinstance(message, SystemMessage):
            results.append({
                **base,
                "type": "session.init",
                "payload": {
                    "sessionId": session_id,
                    "subtype": message.subtype,
                    "data": message.data,
                },
            })

        elif isinstance(message, AssistantMessage):
            # AssistantMessage.content is a list of blocks
            for block in message.content:
                if isinstance(block, TextBlock):
                    results.append({
                        **base,
                        "type": "assistant.text",
                        "payload": {
                            "text": block.text,
                            "model": message.model,
                        },
                    })
                elif isinstance(block, ThinkingBlock):
                    results.append({
                        **base,
                        "type": "assistant.thinking",
                        "payload": {
                            "thinking": block.thinking,
                        },
                    })
                elif isinstance(block, ToolUseBlock):
                    results.append({
                        **base,
                        "type": "tool.use",
                        "payload": {
                            "toolUseId": block.id,
                            "toolName": block.name,
                            "input": block.input,
                        },
                    })
                elif isinstance(block, ToolResultBlock):
                    content = block.content
                    if isinstance(content, list):
                        # Convert list of dicts to string for display
                        content = "\n".join(
                            item.get("text", str(item)) if isinstance(item, dict) else str(item)
                            for item in content
                        )
                    results.append({
                        **base,
                        "type": "tool.result",
                        "payload": {
                            "toolUseId": block.tool_use_id,
                            "content": content or "",
                            "isError": block.is_error or False,
                        },
                    })

        elif isinstance(message, ResultMessage):
            results.append({
                **base,
                "type": "chat.result",
                "payload": {
                    "subtype": message.subtype,
                    "durationMs": message.duration_ms,
                    "durationApiMs": message.duration_api_ms,
                    "isError": message.is_error,
                    "numTurns": message.num_turns,
                    "sessionId": message.session_id,
                    "totalCostUsd": message.total_cost_usd,
                    "usage": message.usage,
                    "result": message.result,
                },
            })
            # Update our tracked session_id from the SDK's actual session_id
            if message.session_id:
                session = self._sessions.get(session_id)
                if session:
                    # Store the SDK session ID so we can resume later
                    session.sdk_session_id = message.session_id

        else:
            # Unknown type — forward as raw
            results.append({
                **base,
                "type": "stream.event",
                "payload": {"raw": str(message)},
            })

        return results


claude_manager = ClaudeManager()
