from fastapi import APIRouter, HTTPException

from ..models.questionnaire_response import AnamnesisRequest, AnamnesisResponse
from ..services.fhir_parser import parse_questionnaire_response
from ..services.text_generation import get_default_generator, TextGenerationError


router = APIRouter()


@router.post("/anamnese", response_model=AnamnesisResponse)
async def generate_anamnesis(payload: AnamnesisRequest) -> AnamnesisResponse:
    """Generate a German medical narrative from a FHIR QuestionnaireResponse."""

    try:
        parsed = parse_questionnaire_response(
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
