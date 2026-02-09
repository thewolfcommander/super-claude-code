"""Project-related Pydantic models."""

from pydantic import BaseModel


class FileNode(BaseModel):
    name: str
    path: str
    is_dir: bool
    size: int = 0
    children: list["FileNode"] | None = None


class BrowseRequest(BaseModel):
    path: str
    depth: int = 2


class ReadFileRequest(BaseModel):
    file_path: str
    offset: int | None = None
    limit: int | None = None


class WriteFileRequest(BaseModel):
    file_path: str
    content: str


class ValidateDirectoryRequest(BaseModel):
    path: str


class ValidateDirectoryResponse(BaseModel):
    valid: bool
    has_git: bool = False
    has_claude: bool = False
    has_package_json: bool = False


class ListDirsRequest(BaseModel):
    path: str


class DirEntry(BaseModel):
    name: str
    path: str
    has_git: bool = False
    has_claude: bool = False
    has_package_json: bool = False
