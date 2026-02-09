"""REST endpoints for git operations."""

import asyncio
import logging

from fastapi import APIRouter, HTTPException, Query

from features.git.models import (
    BranchInfo,
    CheckoutRequest,
    CommitInfo,
    CommitRequest,
    CommitResponse,
    GitStatusResponse,
    PRCreateRequest,
)

logger = logging.getLogger(__name__)

router = APIRouter()


async def _run_git(project_dir: str, *args: str) -> tuple[str, str, int]:
    """Run a git command and return (stdout, stderr, returncode)."""
    proc = await asyncio.create_subprocess_exec(
        "git", *args,
        cwd=project_dir,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, stderr = await proc.communicate()
    return stdout.decode().strip(), stderr.decode().strip(), proc.returncode


@router.get("/status")
async def git_status(project_dir: str = Query(...)):
    stdout, stderr, code = await _run_git(project_dir, "status", "--porcelain", "-b")
    if code != 0:
        raise HTTPException(status_code=400, detail=f"git status failed: {stderr}")

    lines = stdout.split("\n")
    branch = ""
    staged = []
    unstaged = []
    untracked = []

    for line in lines:
        if line.startswith("## "):
            branch = line[3:].split("...")[0]
        elif line.startswith("??"):
            untracked.append(line[3:])
        elif len(line) >= 2:
            if line[0] != " " and line[0] != "?":
                staged.append(line[3:])
            if line[1] != " " and line[1] != "?":
                unstaged.append(line[3:])

    return GitStatusResponse(
        branch=branch,
        staged=staged,
        unstaged=unstaged,
        untracked=untracked,
    )


@router.post("/commit")
async def create_commit(data: CommitRequest):
    # Stage files
    if data.files:
        for f in data.files:
            _, stderr, code = await _run_git(data.project_dir, "add", f)
            if code != 0:
                raise HTTPException(status_code=400, detail=f"git add failed: {stderr}")
    else:
        _, stderr, code = await _run_git(data.project_dir, "add", "-A")
        if code != 0:
            raise HTTPException(status_code=400, detail=f"git add failed: {stderr}")

    # Commit
    stdout, stderr, code = await _run_git(data.project_dir, "commit", "-m", data.message)
    if code != 0:
        raise HTTPException(status_code=400, detail=f"git commit failed: {stderr}")

    # Get commit hash
    hash_out, _, _ = await _run_git(data.project_dir, "rev-parse", "HEAD")
    return CommitResponse(commit_hash=hash_out, status="committed")


@router.get("/branches")
async def list_branches(project_dir: str = Query(...)):
    stdout, stderr, code = await _run_git(project_dir, "branch", "-a", "--format=%(refname:short) %(HEAD)")
    if code != 0:
        raise HTTPException(status_code=400, detail=f"git branch failed: {stderr}")

    branches = []
    for line in stdout.split("\n"):
        if not line.strip():
            continue
        parts = line.strip().split(" ")
        name = parts[0]
        is_current = len(parts) > 1 and parts[1] == "*"
        is_remote = name.startswith("origin/")
        branches.append(BranchInfo(name=name, is_current=is_current, is_remote=is_remote))

    return {"branches": branches, "current": next((b.name for b in branches if b.is_current), "")}


@router.post("/checkout")
async def checkout_branch(data: CheckoutRequest):
    args = ["checkout"]
    if data.create:
        args.append("-b")
    args.append(data.branch)

    stdout, stderr, code = await _run_git(data.project_dir, *args)
    if code != 0:
        raise HTTPException(status_code=400, detail=f"git checkout failed: {stderr}")
    return {"status": "checked_out", "branch": data.branch}


@router.get("/diff")
async def get_diff(project_dir: str = Query(...), staged: bool = Query(False)):
    args = ["diff"]
    if staged:
        args.append("--cached")

    stdout, stderr, code = await _run_git(project_dir, *args)
    if code != 0:
        raise HTTPException(status_code=400, detail=f"git diff failed: {stderr}")
    return {"diff": stdout}


@router.get("/log")
async def get_log(project_dir: str = Query(...), limit: int = Query(20, ge=1, le=100)):
    stdout, stderr, code = await _run_git(
        project_dir,
        "log",
        f"--max-count={limit}",
        "--format=%H|%h|%s|%an|%ai",
    )
    if code != 0:
        raise HTTPException(status_code=400, detail=f"git log failed: {stderr}")

    commits = []
    for line in stdout.split("\n"):
        if not line.strip():
            continue
        parts = line.split("|", 4)
        if len(parts) == 5:
            commits.append(CommitInfo(
                hash=parts[0],
                short_hash=parts[1],
                message=parts[2],
                author=parts[3],
                date=parts[4],
            ))

    return {"commits": commits}


@router.post("/create-pr")
async def create_pr(data: PRCreateRequest):
    """Create a PR using gh CLI."""
    args = ["pr", "create", "--title", data.title, "--body", data.body]
    if data.base:
        args.extend(["--base", data.base])
    if data.head:
        args.extend(["--head", data.head])

    proc = await asyncio.create_subprocess_exec(
        "gh", *args,
        cwd=data.project_dir,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, stderr = await proc.communicate()

    if proc.returncode != 0:
        raise HTTPException(status_code=400, detail=f"gh pr create failed: {stderr.decode()}")

    pr_url = stdout.decode().strip()
    return {"prUrl": pr_url, "status": "created"}
