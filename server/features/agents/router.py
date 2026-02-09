"""Agents management endpoints."""

import json
import logging
import os
from pathlib import Path

import yaml
from fastapi import APIRouter, Query

from exceptions import AgentNotFoundError

from .models import AgentCreateRequest, AgentFrontmatter, AgentInfo, AgentUpdateRequest

logger = logging.getLogger(__name__)
router = APIRouter()

CLAUDE_DIR = Path.home() / ".claude"
PLUGINS_FILE = CLAUDE_DIR / "plugins" / "installed_plugins.json"

# Mapping between YAML camelCase/hyphenated keys and Python underscored fields
_YAML_TO_PYTHON = {
    "disallowedTools": "disallowed_tools",
    "disallowed-tools": "disallowed_tools",
    "permission_mode": "permission_mode",
    "max_turns": "max_turns",
    "maxTurns": "max_turns",
    "max-turns": "max_turns",
    "allowed-tools": "tools",
}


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


def _yaml_fm_to_model(fm: dict) -> AgentFrontmatter:
    """Convert YAML frontmatter dict to AgentFrontmatter model."""
    mapped = {}
    for key, value in fm.items():
        py_key = _YAML_TO_PYTHON.get(key, key.replace("-", "_"))
        mapped[py_key] = value
    return AgentFrontmatter(**mapped)


def _model_to_yaml_fm(fm: AgentFrontmatter) -> dict:
    """Convert AgentFrontmatter model to YAML-ready dict."""
    data = fm.model_dump(exclude_none=True)
    # Use camelCase for certain keys to match Claude Code conventions
    result = {}
    remap = {"disallowed_tools": "disallowedTools", "max_turns": "max_turns"}
    for key, value in data.items():
        yaml_key = remap.get(key, key)
        result[yaml_key] = value
    return result


def _build_agent_md(frontmatter: AgentFrontmatter, content: str) -> str:
    """Build an agent .md file from frontmatter model and body content."""
    fm_dict = _model_to_yaml_fm(frontmatter)
    fm_yaml = yaml.dump(fm_dict, default_flow_style=False, sort_keys=False).strip()
    return f"---\n{fm_yaml}\n---\n\n{content}\n"


def _parse_agent_file(
    agent_path: str, scope: str, plugin_name: str | None = None
) -> AgentInfo | None:
    """Parse an agent .md file into an AgentInfo model."""
    try:
        with open(agent_path, encoding="utf-8") as f:
            raw = f.read()
    except (OSError, UnicodeDecodeError):
        return None

    fm, body = _parse_frontmatter(raw)
    frontmatter = _yaml_fm_to_model(fm)

    # Derive name from filename if not in frontmatter
    name = frontmatter.name or Path(agent_path).stem

    return AgentInfo(
        name=name,
        scope=scope,
        path=agent_path,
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


def _scan_agents(base_dir: Path, scope: str, plugin_name: str | None = None) -> list[AgentInfo]:
    """Scan a directory for agent .md files."""
    agents = []
    if not base_dir.is_dir():
        return agents
    for entry in sorted(base_dir.iterdir()):
        if entry.is_file() and entry.suffix == ".md":
            info = _parse_agent_file(str(entry), scope, plugin_name)
            if info:
                agents.append(info)
    return agents


@router.get("")
async def list_agents(
    project_dir: str | None = Query(None),
    scope: str | None = Query(None),
):
    """List all agents from personal, project, and plugin scopes."""
    agents: list[AgentInfo] = []

    # Personal agents
    if scope is None or scope == "personal":
        personal_dir = CLAUDE_DIR / "agents"
        agents.extend(_scan_agents(personal_dir, "personal"))

    # Project agents
    if project_dir and (scope is None or scope == "project"):
        project_agents_dir = Path(project_dir) / ".claude" / "agents"
        agents.extend(_scan_agents(project_agents_dir, "project"))

    # Plugin agents
    if scope is None or scope == "plugin":
        for plugin in _get_installed_plugins():
            install_path = plugin.get("installPath", "")
            if install_path:
                plugin_name = plugin.get("name", Path(install_path).name)
                plugin_agents_dir = Path(install_path) / "agents"
                agents.extend(_scan_agents(plugin_agents_dir, "plugin", plugin_name))

    return {"agents": [a.model_dump() for a in agents]}


@router.get("/detail")
async def get_agent_detail(path: str = Query(...)):
    """Get full details for a single agent by its file path."""
    if not os.path.isfile(path):
        raise AgentNotFoundError(path)

    if path.startswith(str(CLAUDE_DIR / "agents")):
        scope = "personal"
    elif path.startswith(str(CLAUDE_DIR / "plugins")):
        scope = "plugin"
    else:
        scope = "project"

    info = _parse_agent_file(path, scope)
    if not info:
        raise AgentNotFoundError(path)
    return info.model_dump()


@router.post("")
async def create_agent(data: AgentCreateRequest):
    """Create a new agent."""
    if data.scope == "project":
        if not data.project_dir:
            raise AgentNotFoundError("project_dir required for project-scoped agents")
        base = Path(data.project_dir) / ".claude" / "agents"
    else:
        base = CLAUDE_DIR / "agents"

    base.mkdir(parents=True, exist_ok=True)

    # Sanitize name for filename
    file_name = data.name.lower().replace(" ", "-") + ".md"
    agent_file = base / file_name
    content = _build_agent_md(data.frontmatter, data.content)
    agent_file.write_text(content, encoding="utf-8")

    return {"status": "created", "path": str(agent_file)}


@router.put("")
async def update_agent(data: AgentUpdateRequest):
    """Update an existing agent."""
    if not os.path.isfile(data.path):
        raise AgentNotFoundError(data.path)

    content = _build_agent_md(data.frontmatter, data.content)
    Path(data.path).write_text(content, encoding="utf-8")
    return {"status": "updated"}


@router.delete("")
async def delete_agent(path: str = Query(...)):
    """Delete an agent file."""
    agent_path = Path(path)
    if not agent_path.is_file():
        raise AgentNotFoundError(path)

    agent_path.unlink()
    return {"status": "deleted"}
