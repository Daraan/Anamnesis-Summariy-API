from fastapi import FastAPI

from .frontend.api.routes import router as api_router
from .core.config import settings


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name, debug=settings.debug, timeout=settings.timeout)
    app.include_router(api_router, prefix="/api")
    return app


app = create_app()
