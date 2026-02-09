"""REST endpoints for project/file operations."""

import logging
import os

import aiofiles
from fastapi import APIRouter, HTTPException

from features.projects.models import (
    BrowseRequest,
    DirEntry,
    FileNode,
    ListDirsRequest,
    ReadFileRequest,
    ValidateDirectoryRequest,
    ValidateDirectoryResponse,
    WriteFileRequest,
)

logger = logging.getLogger(__name__)

router = APIRouter()

# Directories to skip when browsing
SKIP_DIRS = {
    "node_modules", ".git", "__pycache__", ".venv", "venv",
    ".next", ".nuxt", "dist", "build", ".cache", ".DS_Store",
}


@router.post("/browse")
async def browse_directory(data: BrowseRequest):
    if not os.path.isdir(data.path):
        raise HTTPException(status_code=400, detail=f"Not a directory: {data.path}")

    tree = _build_tree(data.path, depth=data.depth)
    return {"tree": tree}


@router.post("/read-file")
async def read_file(data: ReadFileRequest):
    if not os.path.isfile(data.file_path):
        raise HTTPException(status_code=404, detail=f"File not found: {data.file_path}")

    try:
        async with aiofiles.open(data.file_path, "r", encoding="utf-8", errors="replace") as f:
            lines = await f.readlines()

        total_lines = len(lines)
        offset = data.offset or 0
        limit = data.limit or 2000

        sliced = lines[offset : offset + limit]
        content = "".join(sliced)

        return {"content": content, "totalLines": total_lines, "offset": offset}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/write-file")
async def write_file(data: WriteFileRequest):
    try:
        os.makedirs(os.path.dirname(data.file_path), exist_ok=True)
        async with aiofiles.open(data.file_path, "w", encoding="utf-8") as f:
            await f.write(data.content)
        return {"status": "written", "bytesWritten": len(data.content.encode("utf-8"))}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/validate-directory")
async def validate_directory(data: ValidateDirectoryRequest):
    path = data.path
    valid = os.path.isdir(path)
    return ValidateDirectoryResponse(
        valid=valid,
        has_git=os.path.isdir(os.path.join(path, ".git")) if valid else False,
        has_claude=os.path.isfile(os.path.join(path, "CLAUDE.md")) if valid else False,
        has_package_json=os.path.isfile(os.path.join(path, "package.json")) if valid else False,
    )


@router.get("/directories")
async def list_recent_directories():
    """Return recent project directories from session history."""
    from core.session_store import session_store

    sessions = await session_store.list_all(limit=50)
    dirs = list(dict.fromkeys(s.project_dir for s in sessions))
    return {"directories": dirs[:20]}


@router.post("/list-dirs")
async def list_dirs(data: ListDirsRequest):
    """List subdirectories of a path for the folder picker.

    Unlike /browse, this shows all directories (including hidden ones
    like .config), returns only directories (no files), and annotates
    each with project markers (git, CLAUDE.md, package.json).
    """
    path = os.path.expanduser(data.path)
    if not os.path.isdir(path):
        raise HTTPException(status_code=400, detail=f"Not a directory: {path}")

    dirs: list[DirEntry] = []
    try:
        entries = sorted(os.scandir(path), key=lambda e: e.name.lower())
        for entry in entries:
            if not entry.is_dir(follow_symlinks=False):
                continue
            if entry.name == ".DS_Store":
                continue
            dirs.append(DirEntry(
                name=entry.name,
                path=entry.path,
                has_git=os.path.isdir(os.path.join(entry.path, ".git")),
                has_claude=os.path.isfile(os.path.join(entry.path, "CLAUDE.md")),
                has_package_json=os.path.isfile(os.path.join(entry.path, "package.json")),
            ))
    except PermissionError:
        pass

    return {
        "path": os.path.abspath(path),
        "parent": os.path.dirname(os.path.abspath(path)),
        "dirs": dirs,
    }


def _build_tree(path: str, depth: int, current_depth: int = 0) -> list[FileNode]:
    if current_depth >= depth:
        return []

    nodes = []
    try:
        entries = sorted(os.scandir(path), key=lambda e: (not e.is_dir(), e.name.lower()))
        for entry in entries:
            if entry.name in SKIP_DIRS or entry.name.startswith("."):
                continue

            node = FileNode(
                name=entry.name,
                path=entry.path,
                is_dir=entry.is_dir(),
                size=entry.stat().st_size if entry.is_file() else 0,
            )

            if entry.is_dir() and current_depth + 1 < depth:
                node.children = _build_tree(entry.path, depth, current_depth + 1)

            nodes.append(node)
    except PermissionError:
        pass

    return nodes
