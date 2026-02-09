"""Agent-related Pydantic models."""

from pydantic import BaseModel


class AgentFrontmatter(BaseModel):
    name: str = ""
    description: str = ""
    model: str | None = None
    tools: list[str] | None = None
    disallowed_tools: list[str] | None = None
    permission_mode: str | None = None
    max_turns: int | None = None
    context: str | None = None
    color: str | None = None


class AgentInfo(BaseModel):
    name: str
    scope: str  # "personal" | "project" | "plugin"
    path: str
    frontmatter: AgentFrontmatter
    content: str = ""
    plugin_name: str | None = None


class AgentCreateRequest(BaseModel):
    name: str
    scope: str = "personal"
    project_dir: str | None = None
    frontmatter: AgentFrontmatter
    content: str


class AgentUpdateRequest(BaseModel):
    path: str
    frontmatter: AgentFrontmatter
    content: str


class AgentDeleteRequest(BaseModel):
    path: str
