# cSpell:ignore männlich weiblich innengeschlecht beeinflusst Formulierungen FHIR Rohformat generierte Anamnese Fließtext
from pydantic import BaseModel, ConfigDict, Field
from typing import Any, Literal


class AnamnesisRequest(BaseModel):
    """Incoming payload for the Anamnese generation endpoint.

    Matches the task specification:

    - gender: "männlich" | "weiblich"
    - questionnaireResponse: FHIR QuestionnaireResponse (R4)
    """

    gender: Literal["männlich", "weiblich"] = Field(
        ..., description="Patient:innengeschlecht, beeinflusst Formulierungen im Text."
    )
    questionnaire_response: dict[str, Any] = Field(
        ...,
        alias="questionnaireResponse",
        description="FHIR QuestionnaireResponse (R4) im Rohformat.",
    )

    model_config = ConfigDict(validate_by_name=True)


class AnamnesisResponse(BaseModel):
    """Outgoing payload containing the generated German narrative.

    Can be extended with additional structured information if desired.
    """

    text: str = Field(..., description="Die generierte Anamnese als Fließtext.")
    debug_output: "dict[str, Any] | None " = Field(
        default=None,
        alias="_debug",
        description="Optional debug output for troubleshooting.",
    )
