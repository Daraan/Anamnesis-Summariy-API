from pydantic import BaseModel
from typing import Optional

import os

_model_choice = os.getenv(
    "HF_MODEL_NAME",
    # possibly:
    "dbmdz/german-gpt2",  # needs fine-tuning
    # Other models need some tweaking of the setup and generation pipeline, to work
    # "openai-community/gpt2"
    # "microsoft/DialoGPT-medium"
    # "google-t5/t5-small" # needs different setup
    # "facebook/mbart-large-50-many-to-many-mmt",  # needs change of setup
    # "EleutherAI/gpt-neo-1.3B",
)
if _model_choice.lower() in ("none", "null", "", "dummy"):
    _model_choice = None


class Settings(BaseModel):
    app_name: str = "Anamnese Generator API"
    debug: bool = True
    hf_model_name: Optional[str] = _model_choice
    timeout: float = 120


settings = Settings()  # could be extended to read from env later
