"""Skills management endpoints."""

import json
import logging
import os
import shutil
from pathlib import Path

import yaml
from fastapi import APIRouter, Query

from exceptions import SkillNotFoundError

from .models import SkillCreateRequest, SkillFrontmatter, SkillInfo, SkillUpdateRequest

logger = logging.getLogger(__name__)
router = APIRouter()

CLAUDE_DIR = Path.home() / ".claude"
PLUGINS_FILE = CLAUDE_DIR / "plugins" / "installed_plugins.json"

# Mapping between YAML hyphenated keys and Python underscored fields
_YAML_TO_PYTHON = {
    "user-invocable": "user_invocable",
    "disable-model-invocation": "disable_model_invocation",
    "allowed-tools": "allowed_tools",
}
_PYTHON_TO_YAML = {v: k for k, v in _YAML_TO_PYTHON.items()}


def _parse_frontmatter(raw: str) -> tuple[dict, str]:
    """Split a markdown file into YAML frontmatter dict and body content."""
    if not raw.startswith("---"):
        return {}, raw

    parts = raw.split("---", 2)
    if len(parts) < 3:
        return {}, raw

    fm_raw = parts[1].strip()
    body = parts[2].strip()
    try:
        fm = yaml.safe_load(fm_raw) or {}
    except yaml.YAMLError:
        fm = {}
    return fm, body


def _yaml_fm_to_model(fm: dict) -> SkillFrontmatter:
    """Convert YAML frontmatter dict (with hyphens) to SkillFrontmatter model."""
    mapped = {}
    for key, value in fm.items():
        py_key = _YAML_TO_PYTHON.get(key, key.replace("-", "_"))
        mapped[py_key] = value
    return SkillFrontmatter(**mapped)


def _model_to_yaml_fm(fm: SkillFrontmatter) -> dict:
    """Convert SkillFrontmatter model to YAML-ready dict (with hyphens)."""
    data = fm.model_dump(exclude_none=True)
    result = {}
    for key, value in data.items():
        yaml_key = _PYTHON_TO_YAML.get(key, key.replace("_", "-"))
        result[yaml_key] = value
    return result


def _build_skill_md(frontmatter: SkillFrontmatter, content: str) -> str:
    """Build a SKILL.md file from frontmatter model and body content."""
    fm_dict = _model_to_yaml_fm(frontmatter)
    fm_yaml = yaml.dump(fm_dict, default_flow_style=False, sort_keys=False).strip()
    return f"---\n{fm_yaml}\n---\n\n{content}\n"


def _parse_skill_file(skill_md_path: str, scope: str, plugin_name: str | None = None) -> SkillInfo | None:
    """Parse a SKILL.md file into a SkillInfo model."""
    try:
        with open(skill_md_path, encoding="utf-8") as f:
            raw = f.read()
    except (OSError, UnicodeDecodeError):
        return None

    fm, body = _parse_frontmatter(raw)
    frontmatter = _yaml_fm_to_model(fm)

    # Derive name from directory name if not in frontmatter
    skill_dir = Path(skill_md_path).parent
    name = frontmatter.name or skill_dir.name

    return SkillInfo(
        name=name,
        scope=scope,
        path=skill_md_path,
        frontmatter=frontmatter,
        content=body,
        plugin_name=plugin_name,
    )


def _get_installed_plugins() -> list[dict]:
    """Read installed plugins from the JSON file."""
    if not PLUGINS_FILE.exists():
        return []
    try:
        data = json.loads(PLUGINS_FILE.read_text(encoding="utf-8"))
        # Handle both v1 (list) and v2 (dict with plugins key) formats
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            plugins = data.get("plugins", {})
            result = []
            for _key, entry in plugins.items():
                if isinstance(entry, dict):
                    result.append(entry)
            return result
        return []
    except (json.JSONDecodeError, OSError):
        return []


def _scan_skills(base_dir: Path, scope: str, plugin_name: str | None = None) -> list[SkillInfo]:
    """Scan a directory for SKILL.md files in subdirectories."""
    skills = []
    if not base_dir.is_dir():
        return skills
    for entry in sorted(base_dir.iterdir()):
        if entry.is_dir():
            skill_md = entry / "SKILL.md"
            if skill_md.is_file():
                info = _parse_skill_file(str(skill_md), scope, plugin_name)
                if info:
                    skills.append(info)
    return skills


@router.get("")
async def list_skills(
    project_dir: str | None = Query(None),
    scope: str | None = Query(None),
):
    """List all skills from personal, project, and plugin scopes."""
    skills: list[SkillInfo] = []

    # Personal skills
    if scope is None or scope == "personal":
        personal_dir = CLAUDE_DIR / "skills"
        skills.extend(_scan_skills(personal_dir, "personal"))

    # Project skills
    if project_dir and (scope is None or scope == "project"):
        project_skills_dir = Path(project_dir) / ".claude" / "skills"
        skills.extend(_scan_skills(project_skills_dir, "project"))

    # Plugin skills
    if scope is None or scope == "plugin":
        for plugin in _get_installed_plugins():
            install_path = plugin.get("installPath", "")
            if install_path:
                plugin_name = plugin.get("name", Path(install_path).name)
                plugin_skills_dir = Path(install_path) / "skills"
                skills.extend(_scan_skills(plugin_skills_dir, "plugin", plugin_name))

    return {"skills": [s.model_dump() for s in skills]}


@router.get("/detail")
async def get_skill_detail(path: str = Query(...)):
    """Get full details for a single skill by its SKILL.md path."""
    if not os.path.isfile(path):
        raise SkillNotFoundError(path)

    # Determine scope from path
    home = str(Path.home())
    if path.startswith(str(CLAUDE_DIR / "skills")):
        scope = "personal"
    elif path.startswith(str(CLAUDE_DIR / "plugins")):
        scope = "plugin"
    else:
        scope = "project"

    info = _parse_skill_file(path, scope)
    if not info:
        raise SkillNotFoundError(path)
    return info.model_dump()


@router.post("")
async def create_skill(data: SkillCreateRequest):
    """Create a new skill."""
    if data.scope == "project":
        if not data.project_dir:
            raise SkillNotFoundError("project_dir required for project-scoped skills")
        base = Path(data.project_dir) / ".claude" / "skills"
    else:
        base = CLAUDE_DIR / "skills"

    # Sanitize name for directory
    dir_name = data.name.lower().replace(" ", "-")
    skill_dir = base / dir_name
    skill_dir.mkdir(parents=True, exist_ok=True)

    skill_md = skill_dir / "SKILL.md"
    content = _build_skill_md(data.frontmatter, data.content)
    skill_md.write_text(content, encoding="utf-8")

    return {"status": "created", "path": str(skill_md)}


@router.put("")
async def update_skill(data: SkillUpdateRequest):
    """Update an existing skill."""
    if not os.path.isfile(data.path):
        raise SkillNotFoundError(data.path)

    content = _build_skill_md(data.frontmatter, data.content)
    Path(data.path).write_text(content, encoding="utf-8")
    return {"status": "updated"}


@router.delete("")
async def delete_skill(path: str = Query(...)):
    """Delete a skill directory."""
    skill_path = Path(path)
    if not skill_path.is_file():
        raise SkillNotFoundError(path)

    # Delete the entire skill directory (parent of SKILL.md)
    skill_dir = skill_path.parent
    shutil.rmtree(str(skill_dir), ignore_errors=True)
    return {"status": "deleted"}
