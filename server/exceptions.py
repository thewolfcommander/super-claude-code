"""Custom exception classes."""


class DashboardException(Exception):
    def __init__(self, message: str, code: str = "INTERNAL_ERROR", status_code: int = 500):
        self.message = message
        self.code = code
        self.status_code = status_code
        super().__init__(message)


class SessionNotFoundError(DashboardException):
    def __init__(self, session_id: str):
        super().__init__(
            message=f"Session not found: {session_id}",
            code="SESSION_NOT_FOUND",
            status_code=404,
        )


class ProjectDirectoryError(DashboardException):
    def __init__(self, path: str, reason: str = "not found"):
        super().__init__(
            message=f"Project directory {reason}: {path}",
            code="PROJECT_DIR_ERROR",
            status_code=400,
        )


class ClaudeSDKError(DashboardException):
    def __init__(self, message: str):
        super().__init__(
            message=f"Claude SDK error: {message}",
            code="CLAUDE_SDK_ERROR",
            status_code=502,
        )


class CodeServerError(DashboardException):
    def __init__(self, message: str):
        super().__init__(
            message=f"code-server error: {message}",
            code="CODE_SERVER_ERROR",
            status_code=500,
        )
