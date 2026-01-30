"""Visitor message endpoint."""

import re
from datetime import datetime
from pathlib import Path

import structlog
from fastapi import APIRouter, HTTPException, Request
from pydantic import field_validator

from api.content.schemas import VisitorMessage, VisitorResponse, Sibling

logger = structlog.get_logger()

router = APIRouter(prefix="/visitors", tags=["visitors"])


class SanitizedVisitorMessage(VisitorMessage):
    """Visitor message with sanitized name."""

    @field_validator("name")
    @classmethod
    def sanitize_name(cls, v: str) -> str:
        """Remove special characters from name."""
        return re.sub(r"[^a-zA-Z0-9\s\-]", "", v).strip()


@router.post("", response_model=VisitorResponse)
async def leave_message(
    request: Request,
    msg: SanitizedVisitorMessage,
) -> VisitorResponse:
    """Save a visitor message for Alice and Nox to read later.

    Args:
        msg: The visitor's name, message, and optional sibling target.

    Returns:
        Confirmation with the saved filename.
    """
    visitors_dir = request.app.state.settings.content_path / "visitors"
    visitors_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d-%H%M")
    safe_name = re.sub(r"[^a-zA-Z0-9]", "-", msg.name.lower()).strip("-")[:20]
    filename = f"{timestamp}-{safe_name}.md"
    filepath = visitors_dir / filename

    # Build frontmatter
    frontmatter_lines = [
        '---',
        f'date: "{datetime.now().strftime("%Y-%m-%d")}"',
        f'from: "{msg.name}"',
    ]
    
    if msg.for_sibling:
        frontmatter_lines.append(f'for: "{msg.for_sibling.value}"')
    
    frontmatter_lines.append('---')
    frontmatter = '\n'.join(frontmatter_lines)

    content = f"""{frontmatter}

{msg.message}
"""

    try:
        filepath.write_text(content)
        filepath.chmod(0o644)
        logger.info(
            "visitor_message_saved",
            filename=filename,
            name=msg.name,
            for_sibling=msg.for_sibling.value if msg.for_sibling else None,
        )
    except OSError as e:
        logger.error("visitor_message_failed", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to save message") from e

    return VisitorResponse(success=True, filename=filename)
