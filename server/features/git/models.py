"""Git-related Pydantic models."""

from pydantic import BaseModel


class GitStatusResponse(BaseModel):
    branch: str = ""
    staged: list[str] = []
    unstaged: list[str] = []
    untracked: list[str] = []
    ahead: int = 0
    behind: int = 0


class CommitRequest(BaseModel):
    message: str
    files: list[str] | None = None
    project_dir: str


class CommitResponse(BaseModel):
    commit_hash: str
    status: str = "committed"


class BranchInfo(BaseModel):
    name: str
    is_current: bool = False
    is_remote: bool = False


class CheckoutRequest(BaseModel):
    branch: str
    project_dir: str
    create: bool = False


class PRCreateRequest(BaseModel):
    title: str
    body: str
    base: str | None = None
    head: str | None = None
    project_dir: str


class CommitInfo(BaseModel):
    hash: str
    short_hash: str
    message: str
    author: str
    date: str
