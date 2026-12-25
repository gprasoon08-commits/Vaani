import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.core.config import Settings
from app.db.session import Database
from app.services.sarvam import close_client

logger = logging.getLogger("vaani")
logger.setLevel(logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    db = Database(app.state.settings.database_url)
    app.state.db = db
    try:
        await db.create_tables()
        yield
    finally:
        await db.engine.dispose()
        await close_client()


def create_app(settings: Settings) -> FastAPI:
    app = FastAPI(title="Vaani", lifespan=lifespan)
    app.state.settings = settings

    @app.get("/api/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    # Keep this catch-all mount after the API routes.
    static_dir = Path(__file__).parent / "static"
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
    return app


app = create_app(Settings())
