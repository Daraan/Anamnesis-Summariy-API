from pydantic import BaseModel
from typing import Optional


class Settings(BaseModel):
    app_name: str = "Anamnese Generator API"
    debug: bool = True
    hf_model_name: Optional[str] = None  # e.g. "dbmdz/german-gpt2"


settings = Settings()  # could be extended to read from env later
