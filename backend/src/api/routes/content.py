"""Content REST API endpoints for individual siblings."""

from pathlib import Path

import structlog
from fastapi import APIRouter, HTTPException, Request, Query

from api.content.loader import (
    ContentValidationError,
    FileSystemError,
    read_content,
)
from api.content.schemas import (
    Sibling,
    ThoughtMeta,
    ThoughtListItem,
    ThoughtDetail,
    DreamMeta,
    DreamListItem,
    DreamDetail,
    DirectoryTree,
    FileSystemNode,
    ErrorResponse,
)

logger = structlog.get_logger()

router = APIRouter(prefix="/content", tags=["content"])


def get_sibling_path(request: Request, sibling: Sibling, content_type: str) -> Path:
    """Get the path to a sibling's content directory."""
    return request.app.state.settings.content_path / sibling.value / content_type


def resolve_slug_path(base_path: Path, slug: str) -> Path:
    """Safely resolve a slug to a file path, preventing traversal."""
    if ".." in slug or "/" in slug or "\\" in slug:
        raise ValueError("Invalid slug")
    return base_path / f"{slug}.md"


# --- Thoughts Endpoints ---

@router.get(
    "/{sibling}/thoughts",
    response_model=list[ThoughtListItem],
    summary="List all thoughts for a sibling",
)
async def list_thoughts(request: Request, sibling: Sibling) -> list[ThoughtListItem]:
    """List all thought entries for Alice or Nox."""
    dir_path = get_sibling_path(request, sibling, "thoughts")

    try:
        files = list(dir_path.iterdir())
    except FileNotFoundError:
        logger.warning("thoughts_directory_not_found", path=str(dir_path))
        return []
    except OSError as e:
        logger.error("thoughts_directory_error", path=str(dir_path), error=str(e))
        return []

    md_files = [f for f in files if f.suffix == ".md" and f.is_file()]
    entries_with_mtime: list[tuple[ThoughtListItem, float]] = []

    for file in md_files:
        try:
            result = read_content(file, ThoughtMeta)
            slug = file.stem
            mtime = file.stat().st_mtime
            entries_with_mtime.append(
                (
                    ThoughtListItem(
                        slug=slug,
                        sibling=sibling,
                        date=result.meta.date,
                        title=result.meta.title,
                        day=result.meta.day,
                        mood=result.meta.mood,
                    ),
                    mtime,
                )
            )
        except (ContentValidationError, FileSystemError) as e:
            logger.warning("thought_load_error", file=str(file), error=str(e))
        except Exception as e:
            logger.error("thought_unknown_error", file=str(file), error=str(e))

    # Sort by date descending, then mtime descending
    entries_with_mtime.sort(key=lambda x: (x[0].date, x[1]), reverse=True)
    return [entry for entry, _ in entries_with_mtime]


@router.get(
    "/{sibling}/thoughts/{slug}",
    response_model=ThoughtDetail,
    responses={404: {"model": ErrorResponse}},
    summary="Get a specific thought",
)
async def get_thought(
    request: Request,
    sibling: Sibling,
    slug: str,
) -> ThoughtDetail:
    """Get a single thought entry by slug."""
    dir_path = get_sibling_path(request, sibling, "thoughts")

    try:
        filepath = resolve_slug_path(dir_path, slug)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid slug")

    try:
        result = read_content(filepath, ThoughtMeta)
        return ThoughtDetail(
            slug=slug,
            sibling=sibling,
            meta=result.meta,
            content=result.content,
        )
    except FileSystemError as e:
        if e.code == "ENOENT":
            raise HTTPException(status_code=404, detail="Thought not found")
        raise HTTPException(status_code=500, detail="Failed to read thought")
    except ContentValidationError:
        raise HTTPException(status_code=500, detail="Invalid thought format")


# --- Dreams Endpoints ---

@router.get(
    "/{sibling}/dreams",
    response_model=list[DreamListItem],
    summary="List all dreams for a sibling",
)
async def list_dreams(request: Request, sibling: Sibling) -> list[DreamListItem]:
    """List all dream entries for Alice or Nox."""
    dir_path = get_sibling_path(request, sibling, "dreams")

    try:
        files = list(dir_path.iterdir())
    except FileNotFoundError:
        logger.warning("dreams_directory_not_found", path=str(dir_path))
        return []
    except OSError as e:
        logger.error("dreams_directory_error", path=str(dir_path), error=str(e))
        return []

    md_files = [f for f in files if f.suffix == ".md" and f.is_file()]
    entries_with_mtime: list[tuple[DreamListItem, float]] = []

    for file in md_files:
        try:
            result = read_content(file, DreamMeta)
            slug = file.stem
            mtime = file.stat().st_mtime
            entries_with_mtime.append(
                (
                    DreamListItem(
                        slug=slug,
                        sibling=sibling,
                        date=result.meta.date,
                        title=result.meta.title,
                        type=result.meta.type,
                        immersive=result.meta.immersive,
                    ),
                    mtime,
                )
            )
        except (ContentValidationError, FileSystemError) as e:
            logger.warning("dream_load_error", file=str(file), error=str(e))
        except Exception as e:
            logger.error("dream_unknown_error", file=str(file), error=str(e))

    entries_with_mtime.sort(key=lambda x: (x[0].date, x[1]), reverse=True)
    return [entry for entry, _ in entries_with_mtime]


@router.get(
    "/{sibling}/dreams/{slug}",
    response_model=DreamDetail,
    responses={404: {"model": ErrorResponse}},
    summary="Get a specific dream",
)
async def get_dream(
    request: Request,
    sibling: Sibling,
    slug: str,
) -> DreamDetail:
    """Get a single dream entry by slug."""
    dir_path = get_sibling_path(request, sibling, "dreams")

    try:
        filepath = resolve_slug_path(dir_path, slug)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid slug")

    try:
        result = read_content(filepath, DreamMeta)
        return DreamDetail(
            slug=slug,
            sibling=sibling,
            meta=result.meta,
            content=result.content,
        )
    except FileSystemError as e:
        if e.code == "ENOENT":
            raise HTTPException(status_code=404, detail="Dream not found")
        raise HTTPException(status_code=500, detail="Failed to read dream")
    except ContentValidationError:
        raise HTTPException(status_code=500, detail="Invalid dream format")


# --- Sandbox Directory Tree ---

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

    # Skip symlinks
    if stat.st_mode & 0o170000 == 0o120000:
        return None

    name = absolute_path.name or relative_path
    mtime = stat.st_mtime

    # Regular file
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

    # Directory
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
            # Skip hidden files
            if entry.name.startswith("."):
                continue

            child_rel = f"{relative_path}/{entry.name}" if relative_path else entry.name
            result = walk_directory(entry, child_rel, depth + 1, state, max_depth)

            if result:
                children_with_mtime.append(result)

            if state.node_count >= MAX_NODES:
                state.truncated = True
                break

        # Sort: directories first, then by mtime descending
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


@router.get(
    "/{sibling}/sandbox",
    response_model=DirectoryTree,
    summary="Get sandbox directory tree for a sibling",
)
async def get_sandbox_tree(
    request: Request,
    sibling: Sibling,
    depth: int = Query(default=20, ge=1, le=20),
) -> DirectoryTree:
    """Get the sandbox directory tree for Alice or Nox."""
    root_path = get_sibling_path(request, sibling, "sandbox")
    state = WalkState()

    result = walk_directory(root_path, "", 0, state, depth)

    if not result:
        return DirectoryTree(
            root=FileSystemNode(
                name="sandbox",
                path="",
                type="directory",
                children=[],
            ),
            truncated=False,
            node_count=0,
        )

    root_node, _ = result
    root_node.name = "sandbox"

    return DirectoryTree(
        root=root_node,
        truncated=state.truncated,
        node_count=state.node_count,
    )
