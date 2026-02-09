"""Plugins management endpoints."""

import asyncio
import json
import logging
from pathlib import Path

from fastapi import APIRouter, Query

from config import settings
from exceptions import PluginError

from .models import (
    InstalledPluginInfo,
    MarketplaceAddRequest,
    MarketplaceInfo,
    MarketplacePluginInfo,
    PluginAuthor,
    PluginInstallRequest,
    PluginMetadata,
    PluginToggleRequest,
    PluginUninstallRequest,
)

logger = logging.getLogger(__name__)
router = APIRouter()

CLAUDE_DIR = Path.home() / ".claude"
PLUGINS_DIR = CLAUDE_DIR / "plugins"
PLUGINS_FILE = PLUGINS_DIR / "installed_plugins.json"
MARKETPLACES_FILE = PLUGINS_DIR / "known_marketplaces.json"


async def _run_claude(*args: str) -> tuple[str, str, int]:
    """Run a claude CLI command and return (stdout, stderr, returncode)."""
    cli_path = settings.resolve_cli_path()
    if not cli_path:
        raise PluginError("Claude CLI not found")

    proc = await asyncio.create_subprocess_exec(
        cli_path, *args,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=120)
    return (
        stdout.decode().strip() if stdout else "",
        stderr.decode().strip() if stderr else "",
        proc.returncode or 0,
    )


def _read_plugin_json(install_path: str) -> PluginMetadata | None:
    """Read .claude-plugin/plugin.json for metadata."""
    plugin_json = Path(install_path) / ".claude-plugin" / "plugin.json"
    if not plugin_json.is_file():
        return None
    try:
        data = json.loads(plugin_json.read_text(encoding="utf-8"))
        author = None
        if "author" in data:
            a = data["author"]
            if isinstance(a, dict):
                author = PluginAuthor(name=a.get("name", ""), email=a.get("email"))
            elif isinstance(a, str):
                author = PluginAuthor(name=a)
        return PluginMetadata(
            name=data.get("name", ""),
            description=data.get("description", ""),
            version=data.get("version"),
            author=author,
        )
    except (json.JSONDecodeError, OSError):
        return None


def _detect_plugin_features(install_path: str) -> dict:
    """Detect which features a plugin provides."""
    p = Path(install_path)
    return {
        "has_agents": (p / "agents").is_dir() and any((p / "agents").iterdir()),
        "has_skills": (p / "skills").is_dir() and any((p / "skills").iterdir()),
        "has_commands": (p / "commands").is_dir() and any((p / "commands").iterdir()),
        "has_mcp": (p / ".mcp.json").is_file(),
    }


def _get_installed_plugins_raw() -> dict:
    """Read the raw installed_plugins.json."""
    if not PLUGINS_FILE.exists():
        return {}
    try:
        return json.loads(PLUGINS_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def _get_installed_names() -> set[str]:
    """Get set of installed plugin names."""
    data = _get_installed_plugins_raw()
    plugins = data.get("plugins", {}) if isinstance(data, dict) else {}
    names = set()
    for _key, entry in plugins.items():
        if isinstance(entry, dict):
            names.add(entry.get("name", ""))
    return names


@router.get("/installed")
async def list_installed():
    """List all installed plugins with enriched metadata."""
    data = _get_installed_plugins_raw()

    if isinstance(data, dict):
        plugins_dict = data.get("plugins", {})
    else:
        plugins_dict = {}

    results: list[InstalledPluginInfo] = []
    for _key, entry in plugins_dict.items():
        if not isinstance(entry, dict):
            continue

        install_path = entry.get("installPath", "")
        metadata = _read_plugin_json(install_path) if install_path else None
        features = _detect_plugin_features(install_path) if install_path else {}

        # Determine enabled status - check disabledPlugins in the JSON
        disabled_plugins = data.get("disabledPlugins", {}) if isinstance(data, dict) else {}
        plugin_name = entry.get("name", "")
        is_enabled = plugin_name not in disabled_plugins

        info = InstalledPluginInfo(
            name=plugin_name,
            marketplace=entry.get("marketplace", ""),
            full_id=f"{plugin_name}@{entry.get('marketplace', '')}",
            scope=entry.get("scope", "user"),
            install_path=install_path,
            version=entry.get("version", ""),
            installed_at=entry.get("installedAt", ""),
            last_updated=entry.get("lastUpdated", entry.get("installedAt", "")),
            git_commit_sha=entry.get("gitCommitSha"),
            metadata=metadata,
            enabled=is_enabled,
            **features,
        )
        results.append(info)

    return {"plugins": [p.model_dump() for p in results]}


@router.get("/marketplace")
async def list_marketplace(marketplace: str | None = Query(None)):
    """List available plugins from marketplace(s)."""
    installed_names = _get_installed_names()
    results: list[MarketplacePluginInfo] = []

    marketplaces_dir = PLUGINS_DIR / "marketplaces"
    if not marketplaces_dir.is_dir():
        return {"plugins": []}

    dirs_to_scan = []
    if marketplace:
        mp_dir = marketplaces_dir / marketplace
        if mp_dir.is_dir():
            dirs_to_scan.append((marketplace, mp_dir))
    else:
        for mp_entry in sorted(marketplaces_dir.iterdir()):
            if mp_entry.is_dir():
                dirs_to_scan.append((mp_entry.name, mp_entry))

    for mp_name, mp_dir in dirs_to_scan:
        # Scan plugins/ subdirectory
        for is_external, sub in [(False, "plugins"), (True, "external_plugins")]:
            plugins_sub = mp_dir / sub
            if not plugins_sub.is_dir():
                continue
            for plugin_dir in sorted(plugins_sub.iterdir()):
                if not plugin_dir.is_dir():
                    continue

                metadata = _read_plugin_json(str(plugin_dir))
                features = _detect_plugin_features(str(plugin_dir))
                plugin_name = metadata.name if metadata and metadata.name else plugin_dir.name

                info = MarketplacePluginInfo(
                    name=plugin_name,
                    marketplace=mp_name,
                    description=metadata.description if metadata else "",
                    author=metadata.author if metadata else None,
                    version=metadata.version if metadata else None,
                    is_external=is_external,
                    is_installed=plugin_name in installed_names,
                    **features,
                )
                results.append(info)

    return {"plugins": [p.model_dump() for p in results]}


@router.get("/marketplaces")
async def list_marketplaces():
    """List known marketplace sources."""
    if not MARKETPLACES_FILE.exists():
        return {"marketplaces": []}

    try:
        data = json.loads(MARKETPLACES_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {"marketplaces": []}

    results: list[MarketplaceInfo] = []
    items = data if isinstance(data, list) else data.get("marketplaces", [])
    for entry in items:
        if isinstance(entry, dict):
            results.append(MarketplaceInfo(
                name=entry.get("name", ""),
                source=entry.get("source", ""),
                repo=entry.get("repo", entry.get("url", "")),
                install_location=entry.get("installLocation", ""),
                last_updated=entry.get("lastUpdated"),
            ))

    return {"marketplaces": [m.model_dump() for m in results]}


@router.post("/install")
async def install_plugin(data: PluginInstallRequest):
    """Install a plugin via the Claude CLI."""
    stdout, stderr, code = await _run_claude("plugin", "install", data.plugin_name)
    if code != 0:
        raise PluginError(stderr or stdout or f"Install failed with code {code}")
    return {"status": "installed", "output": stdout}


@router.post("/uninstall")
async def uninstall_plugin(data: PluginUninstallRequest):
    """Uninstall a plugin via the Claude CLI."""
    stdout, stderr, code = await _run_claude("plugin", "uninstall", data.plugin_name)
    if code != 0:
        raise PluginError(stderr or stdout or f"Uninstall failed with code {code}")
    return {"status": "uninstalled", "output": stdout}


@router.post("/enable")
async def enable_plugin(data: PluginToggleRequest):
    """Enable a plugin via the Claude CLI."""
    stdout, stderr, code = await _run_claude("plugin", "enable", data.plugin_name)
    if code != 0:
        raise PluginError(stderr or stdout or f"Enable failed with code {code}")
    return {"status": "enabled", "output": stdout}


@router.post("/disable")
async def disable_plugin(data: PluginToggleRequest):
    """Disable a plugin via the Claude CLI."""
    stdout, stderr, code = await _run_claude("plugin", "disable", data.plugin_name)
    if code != 0:
        raise PluginError(stderr or stdout or f"Disable failed with code {code}")
    return {"status": "disabled", "output": stdout}


@router.post("/marketplaces/add")
async def add_marketplace(data: MarketplaceAddRequest):
    """Add a new marketplace source via the Claude CLI."""
    stdout, stderr, code = await _run_claude("plugin", "marketplace", "add", data.repo)
    if code != 0:
        raise PluginError(stderr or stdout or f"Failed to add marketplace with code {code}")
    return {"status": "added", "output": stdout}


@router.get("/{name}/detail")
async def get_plugin_detail(name: str):
    """Get detailed info about a single installed plugin."""
    data = _get_installed_plugins_raw()
    plugins = data.get("plugins", {}) if isinstance(data, dict) else {}

    entry = None
    for _key, p in plugins.items():
        if isinstance(p, dict) and p.get("name") == name:
            entry = p
            break

    if not entry:
        raise PluginError(f"Plugin not found: {name}")

    install_path = entry.get("installPath", "")
    metadata = _read_plugin_json(install_path) if install_path else None
    features = _detect_plugin_features(install_path) if install_path else {}

    # List the actual skill/agent/command files
    p = Path(install_path)
    skill_names = []
    agent_names = []
    command_names = []

    if (p / "skills").is_dir():
        for d in sorted((p / "skills").iterdir()):
            if d.is_dir() and (d / "SKILL.md").is_file():
                skill_names.append(d.name)

    if (p / "agents").is_dir():
        for f in sorted((p / "agents").iterdir()):
            if f.is_file() and f.suffix == ".md":
                agent_names.append(f.stem)

    if (p / "commands").is_dir():
        for f in sorted((p / "commands").iterdir()):
            if f.is_file() and f.suffix == ".md":
                command_names.append(f.stem)

    return {
        "name": name,
        "install_path": install_path,
        "metadata": metadata.model_dump() if metadata else None,
        "skills": skill_names,
        "agents": agent_names,
        "commands": command_names,
        "has_mcp": (p / ".mcp.json").is_file(),
        **features,
    }
