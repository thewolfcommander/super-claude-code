"""REST endpoints for slash commands."""

from fastapi import APIRouter, HTTPException, Query

from features.commands.registry import (
    SUBCATEGORIES,
    get_command,
    list_commands,
    search_commands,
)

router = APIRouter()


def _serialize(cmd):
    return {
        "name": cmd.name,
        "category": cmd.category,
        "subcategory": cmd.subcategory,
        "subcategoryLabel": SUBCATEGORIES.get(cmd.subcategory, cmd.subcategory),
        "description": cmd.description,
        "hasArguments": cmd.has_arguments,
        "icon": cmd.icon,
        "promptTemplate": cmd.prompt_template,
    }


@router.get("")
async def get_commands(
    category: str | None = Query(None),
    subcategory: str | None = Query(None),
    q: str | None = Query(None),
):
    if q:
        commands = search_commands(q)
    else:
        commands = list_commands(category=category, subcategory=subcategory)
    return {"commands": [_serialize(c) for c in commands]}


@router.get("/categories")
async def get_categories():
    return {"categories": SUBCATEGORIES}


@router.get("/{name}")
async def get_command_by_name(name: str):
    cmd = get_command(name)
    if not cmd:
        raise HTTPException(status_code=404, detail=f"Command '{name}' not found")
    return _serialize(cmd)
