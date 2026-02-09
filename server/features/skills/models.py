"""Skill-related Pydantic models."""

from pydantic import BaseModel


class SkillFrontmatter(BaseModel):
    name: str = ""
    description: str = ""
    user_invocable: bool | None = None
    disable_model_invocation: bool | None = None
    context: str | None = None
    allowed_tools: list[str] | None = None
    model: str | None = None
    version: str | None = None


class SkillInfo(BaseModel):
    name: str
    scope: str  # "personal" | "project" | "plugin"
    path: str
    frontmatter: SkillFrontmatter
    content: str = ""
    plugin_name: str | None = None


class SkillCreateRequest(BaseModel):
    name: str
    scope: str = "personal"
    project_dir: str | None = None
    frontmatter: SkillFrontmatter
    content: str


class SkillUpdateRequest(BaseModel):
    path: str
    frontmatter: SkillFrontmatter
    content: str


class SkillDeleteRequest(BaseModel):
    path: str
