from typing import Any, Optional

from fhir.resources.questionnaireresponse import QuestionnaireResponse


from pydantic import BaseModel, Field

# Possibly just use a dataclass
class ParsedMedicalData(BaseModel):
    """Container for extracted medical information from the API.

    This can be extended with structured fields (complaints, history, risks, etc.).
    """
    questionaire: QuestionnaireResponse = Field(..., description="The FHIR QuestionnaireResponse object.")
    gender: Optional[str] = Field(None, description="The patient's gender, if available.")
    # TODO: add structured attributes like current_complaints, etc.


def parse_questionnaire_response(
    raw_json: dict[str, Any], gender: Optional[str] = None
) -> ParsedMedicalData:
    """Parse and validate a FHIR QuestionnaireResponse JSON using fhir.resources.

    Raises ValidationError if the JSON is not a valid QuestionnaireResponse.
    """

    q_resp = QuestionnaireResponse.model_validate(raw_json)
    return ParsedMedicalData(questionaire=q_resp, gender=gender)
