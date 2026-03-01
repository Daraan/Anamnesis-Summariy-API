import logging
from fastapi import FastAPI

from ._load_model import download_model
from .core.config import settings
from .frontend.api.routes import router as api_router

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name, debug=settings.debug, timeout=settings.timeout)
    app.include_router(api_router, prefix="/api")
    return app


# Download the hf model at startup
logger.info("Starting model download...")
download_model()
logger.info("Model download completed.")

logger.info("Creating FastAPI app...")
app = create_app()
