"""Plugin-related Pydantic models."""

from pydantic import BaseModel


class PluginAuthor(BaseModel):
    name: str = ""
    email: str | None = None


class PluginMetadata(BaseModel):
    name: str = ""
    description: str = ""
    version: str | None = None
    author: PluginAuthor | None = None


class InstalledPluginInfo(BaseModel):
    name: str
    marketplace: str = ""
    full_id: str = ""
    scope: str = "user"
    install_path: str = ""
    version: str = ""
    installed_at: str = ""
    last_updated: str = ""
    git_commit_sha: str | None = None
    metadata: PluginMetadata | None = None
    has_agents: bool = False
    has_skills: bool = False
    has_commands: bool = False
    has_mcp: bool = False
    enabled: bool = True


class MarketplacePluginInfo(BaseModel):
    name: str
    marketplace: str = ""
    description: str = ""
    author: PluginAuthor | None = None
    version: str | None = None
    is_external: bool = False
    is_installed: bool = False
    has_agents: bool = False
    has_skills: bool = False
    has_commands: bool = False
    has_mcp: bool = False


class MarketplaceInfo(BaseModel):
    name: str
    source: str = ""
    repo: str = ""
    install_location: str = ""
    last_updated: str | None = None


class PluginInstallRequest(BaseModel):
    plugin_name: str


class PluginUninstallRequest(BaseModel):
    plugin_name: str


class PluginToggleRequest(BaseModel):
    plugin_name: str


class MarketplaceAddRequest(BaseModel):
    repo: str
