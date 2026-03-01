from pydantic import BaseModel
from typing import Optional

import os

_model_choice = os.getenv("HF_MODEL_NAME", "dbmdz/german-gpt2")
if _model_choice.lower() in ("none", "null", "", "dummy"):
    _model_choice = None


class Settings(BaseModel):
    app_name: str = "Anamnese Generator API"
    debug: bool = True
    hf_model_name: Optional[str] = _model_choice
    timeout: float = 120


settings = Settings()  # could be extended to read from env later
