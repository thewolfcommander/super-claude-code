"""Terminal streamer — opens a macOS Terminal window and streams ANSI-formatted chat output."""

import asyncio
import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path

logger = logging.getLogger(__name__)

LOG_DIR = Path("/tmp/claude-dashboard")

# ANSI escape codes
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
ITALIC = "\033[3m"
CYAN = "\033[36m"
WHITE = "\033[37m"
YELLOW = "\033[33m"
GREEN = "\033[32m"
RED = "\033[31m"
MAGENTA = "\033[35m"
GRAY = "\033[90m"


class TerminalStreamer:
    """Writes ANSI-formatted chat messages to session log files and opens macOS Terminal windows."""

    def __init__(self):
        self._sessions: dict[str, Path] = {}  # session_id -> log file path

    async def open_session(self, session_id: str, project_dir: str, model: str = "") -> None:
        """Create a log file and open a Terminal.app window tailing it."""
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        log_path = LOG_DIR / f"{session_id}.log"
        self._sessions[session_id] = log_path

        short_id = session_id[:8]
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        model_label = model or "default"
        # Truncate long paths for display
        proj_display = project_dir if len(project_dir) <= 50 else "..." + project_dir[-47:]

        header = (
            f"\n"
            f"  {BOLD}Claude Code Dashboard{RESET} · Session {CYAN}{short_id}{RESET}\n"
            f"  {GRAY}Project: {proj_display}{RESET}\n"
            f"  {GRAY}Model: {model_label} · {now}{RESET}\n"
            f"  {DIM}{'─' * 50}{RESET}\n"
        )
        log_path.write_text(header)
        logger.info(f"Terminal log created at {log_path} for session {short_id}")

        # Open Terminal.app with tail -f
        await self._open_terminal(log_path, short_id)

    async def _open_terminal(self, log_path: Path, label: str) -> None:
        """Use osascript to open Terminal.app with tail -f on the log file."""
        script = (
            'tell application "Terminal"\n'
            '    activate\n'
            f'    do script "tail -f -n +1 \\"{log_path}\\"; exit"\n'
            'end tell'
        )
        try:
            proc = await asyncio.create_subprocess_exec(
                "osascript", "-e", script,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=10)
            if proc.returncode == 0:
                logger.info(f"Opened Terminal for session {label}")
            else:
                logger.warning(f"osascript failed (rc={proc.returncode}): {stderr.decode()}")
        except Exception as e:
            logger.warning(f"Could not open Terminal.app: {e}")

    def write_user_prompt(self, session_id: str, prompt: str) -> None:
        """Write a user prompt to the terminal log."""
        log_path = self._sessions.get(session_id)
        if not log_path:
            return
        formatted = f"\n{BOLD}{CYAN}You >{RESET} {prompt}\n"
        self._append(log_path, formatted)

    def write_message(self, session_id: str, message: dict) -> None:
        """Write a translated WS message to the terminal log."""
        log_path = self._sessions.get(session_id)
        if not log_path:
            return

        formatted = self._format_message(message)
        if formatted:
            self._append(log_path, formatted)

    def close_session(self, session_id: str) -> None:
        """Write a footer and remove session tracking."""
        log_path = self._sessions.pop(session_id, None)
        if log_path:
            self._append(log_path, f"\n{DIM}{'─' * 54}{RESET}\n{DIM}Session ended.{RESET}\n")

    def _format_message(self, message: dict) -> str:
        """Convert a WS message dict to ANSI-formatted text."""
        msg_type = message.get("type", "")
        payload = message.get("payload", {})

        if msg_type == "assistant.text":
            text = payload.get("text", "")
            return f"\n{BOLD}{GREEN}Claude >{RESET} {text}\n"

        elif msg_type == "assistant.thinking":
            thinking = payload.get("thinking", "")
            # Truncate long thinking blocks
            if len(thinking) > 300:
                thinking = thinking[:300] + "..."
            return f"\n{DIM}{ITALIC}{GRAY}  (thinking) {thinking}{RESET}\n"

        elif msg_type == "tool.use":
            tool_name = payload.get("toolName", "?")
            tool_input = payload.get("input", {})
            # Build a compact summary of the input
            summary = self._summarize_tool_input(tool_name, tool_input)
            return f"\n  {YELLOW}▸ {tool_name}{RESET}  {DIM}{summary}{RESET}\n"

        elif msg_type == "tool.result":
            content = payload.get("content", "")
            is_error = payload.get("isError", False)
            # Truncate long results
            lines = content.split("\n")
            if len(lines) > 5:
                content = "\n".join(lines[:5]) + f"\n    ... ({len(lines) - 5} more lines)"
            elif len(content) > 500:
                content = content[:500] + "..."
            color = RED if is_error else GRAY
            return f"  {color}◂ {content}{RESET}\n"

        elif msg_type == "chat.result":
            cost = payload.get("totalCostUsd")
            turns = payload.get("numTurns", 0)
            duration = payload.get("durationMs", 0)
            cost_str = f"${cost:.4f}" if cost else "–"
            dur_str = f"{duration / 1000:.1f}s" if duration else "–"
            return f"\n  {DIM}── Cost: {cost_str} · {turns} turns · {dur_str} ──{RESET}\n"

        elif msg_type == "session.init":
            return ""  # Already shown in header

        elif msg_type == "error":
            err_msg = payload.get("message", "Unknown error")
            return f"\n  {RED}{BOLD}Error:{RESET} {RED}{err_msg}{RESET}\n"

        return ""

    def _summarize_tool_input(self, tool_name: str, tool_input: dict) -> str:
        """Create a compact one-line summary of tool input."""
        if not tool_input:
            return ""

        # Common patterns
        if tool_name in ("Read", "Glob", "Grep"):
            path = tool_input.get("file_path") or tool_input.get("path") or tool_input.get("pattern", "")
            return str(path)
        elif tool_name == "Edit":
            path = tool_input.get("file_path", "")
            return str(path)
        elif tool_name == "Write":
            path = tool_input.get("file_path", "")
            return str(path)
        elif tool_name == "Bash":
            cmd = tool_input.get("command", "")
            if len(cmd) > 80:
                cmd = cmd[:80] + "..."
            return cmd
        elif tool_name == "WebSearch":
            return tool_input.get("query", "")
        else:
            # Generic: show first string value
            for v in tool_input.values():
                if isinstance(v, str) and v:
                    return v[:80] if len(str(v)) > 80 else str(v)
            return ""

    def _append(self, log_path: Path, text: str) -> None:
        """Append text to a log file."""
        try:
            with open(log_path, "a") as f:
                f.write(text)
        except OSError as e:
            logger.warning(f"Could not write to terminal log {log_path}: {e}")

    def get_log_path(self, session_id: str) -> Path | None:
        return self._sessions.get(session_id)


terminal_streamer = TerminalStreamer()
