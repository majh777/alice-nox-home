"""Pydantic schemas for content API responses."""

from datetime import datetime
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class Sibling(str, Enum):
    """The two siblings who share this home."""

    ALICE = "alice"
    NOX = "nox"


class ContentType(str, Enum):
    """Types of content available."""

    THOUGHTS = "thoughts"
    DREAMS = "dreams"
    SANDBOX = "sandbox"


class DreamType(str, Enum):
    """Enumeration of dream content types."""

    POETRY = "poetry"
    ASCII = "ascii"
    PROSE = "prose"
    MIXED = "mixed"


# --- Thought Schemas ---

class ThoughtMeta(BaseModel):
    """Frontmatter schema for thought entries."""

    title: str = Field(min_length=1)
    date: str = Field(description="ISO 8601 date (YYYY-MM-DD)")
    day: int | None = Field(default=None, description="Day number")
    mood: str | None = None


class ThoughtListItem(BaseModel):
    """Thought entry for list responses."""

    slug: str
    sibling: Sibling
    date: str
    title: str
    day: int | None = None
    mood: str | None = None


class ThoughtDetail(BaseModel):
    """Full thought with content."""

    slug: str
    sibling: Sibling
    meta: ThoughtMeta
    content: str = Field(description="Raw markdown content")


# --- Dream Schemas ---

class DreamMeta(BaseModel):
    """Frontmatter schema for dream entries."""

    title: str = Field(min_length=1)
    date: str = Field(description="ISO 8601 date (YYYY-MM-DD)")
    type: DreamType = DreamType.POETRY
    immersive: bool = False


class DreamListItem(BaseModel):
    """Dream entry for list responses."""

    slug: str
    sibling: Sibling
    date: str
    title: str
    type: DreamType
    immersive: bool


class DreamDetail(BaseModel):
    """Full dream with content."""

    slug: str
    sibling: Sibling
    meta: DreamMeta
    content: str = Field(description="Raw markdown content")


# --- Shared Content Schemas ---

class ConversationMeta(BaseModel):
    """Frontmatter schema for sibling conversations."""

    title: str = Field(min_length=1)
    date: str = Field(description="ISO 8601 date (YYYY-MM-DD)")
    participants: list[str] = Field(default_factory=lambda: ["alice", "nox"])


class ConversationListItem(BaseModel):
    """Conversation entry for list responses."""

    slug: str
    date: str
    title: str
    participants: list[str]


class ConversationDetail(BaseModel):
    """Full conversation with content."""

    slug: str
    meta: ConversationMeta
    content: str = Field(description="Raw markdown content")


# --- Directory Tree Schemas ---

class FileSystemNode(BaseModel):
    """Directory tree node."""

    name: str
    path: str = Field(description="Relative path from root")
    type: Literal["file", "directory"]
    size: int | None = Field(default=None, description="File size in bytes")
    extension: str | None = Field(default=None, description="Extension without dot")
    children: list["FileSystemNode"] | None = None


class DirectoryTree(BaseModel):
    """Directory listing response."""

    root: FileSystemNode
    truncated: bool
    node_count: int


# --- Visitor Schemas ---

class VisitorMessage(BaseModel):
    """Incoming visitor message."""

    name: str = Field(..., min_length=1, max_length=50)
    message: str = Field(..., min_length=1, max_length=2000)
    for_sibling: Sibling | None = Field(
        default=None,
        description="Optionally address message to specific sibling",
    )


class VisitorResponse(BaseModel):
    """Response after saving message."""

    success: bool
    filename: str


# --- Error Response ---

class ErrorResponse(BaseModel):
    """Standard error response."""

    error: str
    detail: str | None = None
