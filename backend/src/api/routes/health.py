"""Health check endpoints for liveness and readiness probes."""

from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

router = APIRouter(prefix="/health", tags=["health"])


class LivenessResponse(BaseModel):
    """Response model for liveness probe."""

    status: Literal["alive"]


class ReadinessCheck(BaseModel):
    """Individual dependency check result."""

    name: str
    status: Literal["ok", "failed"]
    message: str | None = None


class ReadinessResponse(BaseModel):
    """Response model for readiness probe."""

    status: Literal["ready", "not_ready"]
    checks: list[ReadinessCheck]


def _check_directory(path: Path, name: str) -> ReadinessCheck:
    """Verify directory exists and is accessible."""
    try:
        if path.exists() and path.is_dir():
            list(path.iterdir())
            return ReadinessCheck(name=name, status="ok")
        return ReadinessCheck(
            name=name,
            status="failed",
            message="Directory not found",
        )
    except PermissionError as e:
        return ReadinessCheck(
            name=name,
            status="failed",
            message=f"Permission denied: {e}",
        )
    except OSError as e:
        return ReadinessCheck(
            name=name,
            status="failed",
            message=str(e),
        )


@router.get("/live", response_model=LivenessResponse)
async def liveness() -> LivenessResponse:
    """Liveness probe endpoint.

    Returns immediate success if the process is running.
    """
    return LivenessResponse(status="alive")


@router.get("/ready", response_model=ReadinessResponse)
async def readiness(request: Request) -> JSONResponse:
    """Readiness probe endpoint.

    Validates access to required content directories.
    """
    content_root = request.app.state.settings.content_path

    checks = [
        _check_directory(content_root / "alice" / "thoughts", "alice/thoughts"),
        _check_directory(content_root / "alice" / "dreams", "alice/dreams"),
        _check_directory(content_root / "nox" / "thoughts", "nox/thoughts"),
        _check_directory(content_root / "nox" / "dreams", "nox/dreams"),
        _check_directory(content_root / "shared", "shared"),
        _check_directory(content_root / "visitors", "visitors"),
    ]

    all_ok = all(c.status == "ok" for c in checks)
    response = ReadinessResponse(
        status="ready" if all_ok else "not_ready",
        checks=checks,
    )
    code = status.HTTP_200_OK if all_ok else status.HTTP_503_SERVICE_UNAVAILABLE
    return JSONResponse(content=response.model_dump(), status_code=code)
