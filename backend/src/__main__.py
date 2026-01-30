"""Entry point for running the API server."""

import uvicorn

from api.app import create_app
from api.config import Settings

if __name__ == "__main__":
    settings = Settings()
    app = create_app(settings)
    
    uvicorn.run(
        app,
        host=settings.host,
        port=settings.port,
        log_level="info" if settings.debug else "warning",
    )
