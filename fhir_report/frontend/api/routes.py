from fastapi import APIRouter, HTTPException

from fhir_report.frontend.models.questionnaire_response import AnamnesisRequest, AnamnesisResponse
from fhir_report.services.fhir_parser import ParsedMedicalData
from fhir_report.services.output.text_generation import (
    get_default_generator,
    TextGenerationError,
)


router = APIRouter()


@router.post("/anamnese", response_model=AnamnesisResponse)
async def generate_anamnesis(payload: AnamnesisRequest) -> AnamnesisResponse:
    """Generate a German medical narrative from a FHIR QuestionnaireResponse."""
    try:
        parsed = ParsedMedicalData.parse(
            payload.questionnaire_response,
            gender=payload.gender,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid FHIR QuestionnaireResponse: {exc}") from exc

    generator = get_default_generator()

    try:
        text = generator.generate(parsed)
    except TextGenerationError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return AnamnesisResponse(text=text)
