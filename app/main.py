import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.core.config import Settings

logger = logging.getLogger("vaani")
logger.setLevel(logging.INFO)

def create_app(settings: Settings) -> FastAPI:
    app = FastAPI(title="Vaani")
    app.state.settings = settings

    @app.get("/api/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    # Keep this catch-all mount after the API routes.
    static_dir = Path(__file__).parent / "static"
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
    return app


app = create_app(Settings())
