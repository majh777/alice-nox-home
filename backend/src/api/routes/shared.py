"""Shared content endpoints (conversations, projects, gifts)."""

from pathlib import Path

import structlog
from fastapi import APIRouter, HTTPException, Request, Query

from api.content.loader import (
    ContentValidationError,
    FileSystemError,
    read_content,
)
from api.content.schemas import (
    ConversationMeta,
    ConversationListItem,
    ConversationDetail,
    DirectoryTree,
    FileSystemNode,
    ErrorResponse,
)

logger = structlog.get_logger()

router = APIRouter(prefix="/shared", tags=["shared"])


def get_shared_path(request: Request, content_type: str) -> Path:
    """Get the path to a shared content directory."""
    return request.app.state.settings.content_path / "shared" / content_type


def resolve_slug_path(base_path: Path, slug: str) -> Path:
    """Safely resolve a slug to a file path."""
    if ".." in slug or "/" in slug or "\\" in slug:
        raise ValueError("Invalid slug")
    return base_path / f"{slug}.md"


# --- Conversations ---

@router.get(
    "/conversations",
    response_model=list[ConversationListItem],
    summary="List all sibling conversations",
)
async def list_conversations(request: Request) -> list[ConversationListItem]:
    """List all conversations between Alice and Nox."""
    dir_path = get_shared_path(request, "conversations")

    try:
        files = list(dir_path.iterdir())
    except FileNotFoundError:
        logger.warning("conversations_directory_not_found", path=str(dir_path))
        return []
    except OSError as e:
        logger.error("conversations_directory_error", path=str(dir_path), error=str(e))
        return []

    md_files = [f for f in files if f.suffix == ".md" and f.is_file()]
    entries_with_mtime: list[tuple[ConversationListItem, float]] = []

    for file in md_files:
        try:
            result = read_content(file, ConversationMeta)
            slug = file.stem
            mtime = file.stat().st_mtime
            entries_with_mtime.append(
                (
                    ConversationListItem(
                        slug=slug,
                        date=result.meta.date,
                        title=result.meta.title,
                        participants=result.meta.participants,
                    ),
                    mtime,
                )
            )
        except (ContentValidationError, FileSystemError) as e:
            logger.warning("conversation_load_error", file=str(file), error=str(e))
        except Exception as e:
            logger.error("conversation_unknown_error", file=str(file), error=str(e))

    entries_with_mtime.sort(key=lambda x: (x[0].date, x[1]), reverse=True)
    return [entry for entry, _ in entries_with_mtime]


@router.get(
    "/conversations/{slug}",
    response_model=ConversationDetail,
    responses={404: {"model": ErrorResponse}},
    summary="Get a specific conversation",
)
async def get_conversation(request: Request, slug: str) -> ConversationDetail:
    """Get a single conversation by slug."""
    dir_path = get_shared_path(request, "conversations")

    try:
        filepath = resolve_slug_path(dir_path, slug)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid slug")

    try:
        result = read_content(filepath, ConversationMeta)
        return ConversationDetail(
            slug=slug,
            meta=result.meta,
            content=result.content,
        )
    except FileSystemError as e:
        if e.code == "ENOENT":
            raise HTTPException(status_code=404, detail="Conversation not found")
        raise HTTPException(status_code=500, detail="Failed to read conversation")
    except ContentValidationError:
        raise HTTPException(status_code=500, detail="Invalid conversation format")


# --- Directory Tree Walker ---

MAX_DEPTH = 20
MAX_NODES = 5000


class WalkState:
    """Mutable state container for directory traversal."""

    def __init__(self) -> None:
        self.node_count = 0
        self.truncated = False


def walk_directory(
    absolute_path: Path,
    relative_path: str,
    depth: int,
    state: WalkState,
    max_depth: int = MAX_DEPTH,
) -> tuple[FileSystemNode, float] | None:
    """Recursively walk a directory and build a tree structure."""
    if depth > max_depth or state.node_count >= MAX_NODES:
        state.truncated = True
        return None

    try:
        stat = absolute_path.lstat()
    except OSError:
        return None

    if stat.st_mode & 0o170000 == 0o120000:
        return None

    name = absolute_path.name or relative_path
    mtime = stat.st_mtime

    if stat.st_mode & 0o170000 == 0o100000:
        state.node_count += 1
        ext = absolute_path.suffix
        return (
            FileSystemNode(
                name=name,
                path=relative_path,
                type="file",
                size=stat.st_size,
                extension=ext[1:] if ext else None,
            ),
            mtime,
        )

    if stat.st_mode & 0o170000 == 0o040000:
        state.node_count += 1

        try:
            entries = list(absolute_path.iterdir())
        except OSError:
            return (
                FileSystemNode(
                    name=name,
                    path=relative_path,
                    type="directory",
                    children=[],
                ),
                mtime,
            )

        children_with_mtime: list[tuple[FileSystemNode, float]] = []

        for entry in entries:
            if entry.name.startswith("."):
                continue

            child_rel = f"{relative_path}/{entry.name}" if relative_path else entry.name
            result = walk_directory(entry, child_rel, depth + 1, state, max_depth)

            if result:
                children_with_mtime.append(result)

            if state.node_count >= MAX_NODES:
                state.truncated = True
                break

        children_with_mtime.sort(
            key=lambda x: (0 if x[0].type == "directory" else 1, -x[1])
        )
        children = [node for node, _ in children_with_mtime]

        return (
            FileSystemNode(
                name=name,
                path=relative_path,
                type="directory",
                children=children,
            ),
            mtime,
        )

    return None


# --- Projects and Gifts Directory Trees ---

@router.get(
    "/projects",
    response_model=DirectoryTree,
    summary="Get shared projects directory tree",
)
async def get_projects_tree(
    request: Request,
    depth: int = Query(default=20, ge=1, le=20),
) -> DirectoryTree:
    """Get the shared projects directory tree."""
    root_path = get_shared_path(request, "projects")
    state = WalkState()

    result = walk_directory(root_path, "", 0, state, depth)

    if not result:
        return DirectoryTree(
            root=FileSystemNode(
                name="projects",
                path="",
                type="directory",
                children=[],
            ),
            truncated=False,
            node_count=0,
        )

    root_node, _ = result
    root_node.name = "projects"

    return DirectoryTree(
        root=root_node,
        truncated=state.truncated,
        node_count=state.node_count,
    )


@router.get(
    "/gifts",
    response_model=DirectoryTree,
    summary="Get shared gifts directory tree",
)
async def get_gifts_tree(
    request: Request,
    depth: int = Query(default=20, ge=1, le=20),
) -> DirectoryTree:
    """Get the shared gifts directory tree."""
    root_path = get_shared_path(request, "gifts")
    state = WalkState()

    result = walk_directory(root_path, "", 0, state, depth)

    if not result:
        return DirectoryTree(
            root=FileSystemNode(
                name="gifts",
                path="",
                type="directory",
                children=[],
            ),
            truncated=False,
            node_count=0,
        )

    root_node, _ = result
    root_node.name = "gifts"

    return DirectoryTree(
        root=root_node,
        truncated=state.truncated,
        node_count=state.node_count,
    )
