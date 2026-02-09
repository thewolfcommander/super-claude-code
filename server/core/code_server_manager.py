"""Manages the code-server (VS Code) subprocess lifecycle."""

import asyncio
import logging
import os
import shutil

from config import settings
from exceptions import CodeServerError

logger = logging.getLogger(__name__)

# Persists the last project dir so auto-start can resume where user left off
_LAST_DIR_FILE = os.path.join(os.path.abspath(settings.code_server_data_dir), ".last_project_dir")


class CodeServerManager:
    def __init__(self):
        self._process: asyncio.subprocess.Process | None = None
        self._installed: bool = False
        self._path: str | None = None
        self._version: str | None = None
        self._port: int = settings.code_server_port
        self._project_dir: str | None = None
        self._drain_task: asyncio.Task | None = None
        self._data_dir: str = os.path.abspath(settings.code_server_data_dir)

    @property
    def _is_alive(self) -> bool:
        return self._process is not None and self._process.returncode is None

    async def detect(self) -> dict:
        """Find code-server binary and get its version."""
        path = settings.code_server_path or shutil.which("code-server")
        if not path:
            self._installed = False
            self._path = None
            self._version = None
            return self.status()

        self._installed = True
        self._path = path

        try:
            proc = await asyncio.create_subprocess_exec(
                path, "--version",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=10)
            if proc.returncode == 0:
                # code-server --version outputs multiple lines, first line is the version
                raw = stdout.decode().strip().split("\n")[0].strip()
                self._version = raw
        except Exception as e:
            logger.warning(f"Could not get code-server version: {e}")

        return self.status()

    async def start(self, project_dir: str, port: int | None = None) -> dict:
        """Start code-server subprocess for the given project directory."""
        if not self._installed or not self._path:
            raise CodeServerError("code-server is not installed")

        if self._is_alive:
            raise CodeServerError("code-server is already running")

        use_port = port or self._port

        # Ensure data dir exists for state persistence
        os.makedirs(self._data_dir, exist_ok=True)

        cmd = [
            self._path,
            "--auth", "none",
            "--bind-addr", f"127.0.0.1:{use_port}",
            "--user-data-dir", os.path.join(self._data_dir, "user-data"),
            "--extensions-dir", os.path.join(self._data_dir, "extensions"),
            "--disable-telemetry",
            "--disable-update-check",
            project_dir,
        ]

        logger.info(f"Starting code-server on port {use_port} for {project_dir}")

        self._process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        self._port = use_port
        self._project_dir = project_dir

        # Background task to drain stdout/stderr so pipes don't fill up
        self._drain_task = asyncio.create_task(self._drain_output())

        # Wait for code-server to be ready
        ready = await self._wait_for_ready(use_port)
        if not ready:
            # Check if process died
            if not self._is_alive:
                raise CodeServerError("code-server process exited unexpectedly")
            raise CodeServerError(f"code-server did not become ready on port {use_port}")

        # Persist last project dir for auto-start recovery
        self._save_last_project_dir(project_dir)

        logger.info(f"code-server is ready on http://127.0.0.1:{use_port}")
        return {"status": "started", "port": use_port, "projectDir": project_dir}

    async def stop(self) -> dict:
        """Gracefully stop code-server."""
        if not self._is_alive:
            self._process = None
            return {"status": "stopped"}

        logger.info("Stopping code-server...")
        self._process.terminate()
        try:
            await asyncio.wait_for(self._process.wait(), timeout=5.0)
        except asyncio.TimeoutError:
            logger.warning("code-server did not exit gracefully, killing")
            self._process.kill()
            await self._process.wait()

        self._process = None
        self._project_dir = None

        if self._drain_task and not self._drain_task.done():
            self._drain_task.cancel()
            try:
                await self._drain_task
            except asyncio.CancelledError:
                pass
        self._drain_task = None

        logger.info("code-server stopped")
        return {"status": "stopped"}

    async def restart(self, project_dir: str) -> dict:
        """Stop and restart code-server with a new project directory."""
        await self.stop()
        return await self.start(project_dir)

    def status(self) -> dict:
        """Return current code-server status."""
        return {
            "installed": self._installed,
            "running": self._is_alive,
            "port": self._port if self._is_alive else None,
            "projectDir": self._project_dir if self._is_alive else None,
            "path": self._path,
            "version": self._version,
        }

    def get_last_project_dir(self) -> str | None:
        """Read the last project directory from disk (for auto-start recovery)."""
        try:
            if os.path.exists(_LAST_DIR_FILE):
                with open(_LAST_DIR_FILE, "r") as f:
                    path = f.read().strip()
                if path and os.path.isdir(path):
                    return path
        except Exception:
            pass
        return None

    def _save_last_project_dir(self, project_dir: str) -> None:
        """Persist the project directory so auto-start can recover it."""
        try:
            os.makedirs(os.path.dirname(_LAST_DIR_FILE), exist_ok=True)
            with open(_LAST_DIR_FILE, "w") as f:
                f.write(project_dir)
        except Exception as e:
            logger.debug(f"Could not save last project dir: {e}")

    async def _wait_for_ready(self, port: int, retries: int = 10, delay: float = 1.0) -> bool:
        """Poll TCP port until code-server is accepting connections."""
        for i in range(retries):
            if not self._is_alive:
                return False
            try:
                reader, writer = await asyncio.wait_for(
                    asyncio.open_connection("127.0.0.1", port), timeout=2.0
                )
                writer.close()
                await writer.wait_closed()
                return True
            except (ConnectionRefusedError, asyncio.TimeoutError, OSError):
                if i < retries - 1:
                    await asyncio.sleep(delay)
        return False

    async def _drain_output(self):
        """Read and discard stdout/stderr to prevent pipe buffer from filling."""
        if not self._process:
            return
        try:
            async def drain(stream):
                if stream is None:
                    return
                while True:
                    line = await stream.readline()
                    if not line:
                        break

            await asyncio.gather(
                drain(self._process.stdout),
                drain(self._process.stderr),
            )
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.debug(f"code-server output drain error: {e}")


code_server_manager = CodeServerManager()
