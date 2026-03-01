from __future__ import annotations

from typing import Any
from typing_extensions import Self

from fhir.resources.questionnaireresponse import QuestionnaireResponse


from pydantic import BaseModel, Field


# Possibly just use a dataclass
class ParsedMedicalData(BaseModel):
    """Container for extracted medical information from the API.

    This can be extended with structured fields (complaints, history, risks, etc.).
    """

    questionnaire: QuestionnaireResponse = Field(..., description="The FHIR QuestionnaireResponse object.")
    gender: str = Field(..., description="The patient's gender, if available.")

    @classmethod
    def parse(cls, raw_json: dict[str, Any], gender: str) -> Self:
        q_resp = QuestionnaireResponse.model_validate(raw_json)
        return cls(questionnaire=q_resp, gender=gender)
