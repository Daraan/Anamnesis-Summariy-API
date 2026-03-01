import logging
from typing import TYPE_CHECKING, Optional

from fhir_report.core.config import settings as _default_settings
from fhir_report.core.types import Strings
from fhir_report.services.fhir_parser import ParsedMedicalData
from fhir_report.services.output.text_preprocessing import FHIRtoPrompt, PromptBuilder, SimplePrompt

if TYPE_CHECKING:
    from transformers import Pipeline

logger = logging.getLogger(__name__)


class TextGenerationError(Exception):
    pass


class AnamnesisTextGenerator:
    """Abstraction around the underlying German text generation model.

    For now this implementation prefers a HuggingFace transformers model
    if configured, but falls back to a deterministic template-based text
    so the system works out of the box.
    """

    def __init__(
        self,
        model_name: Optional[str] = None,
        prompt_builder: Optional[PromptBuilder] = None,
    ):
        self._model_name = model_name or _default_settings.hf_model_name
        """HuggingFace model to use for the text-generation"""
        self._pipeline: Optional[Pipeline] = None
        self._prompt_builder: PromptBuilder = prompt_builder or SimplePrompt()

        if self._model_name:
            try:
                from transformers import pipeline

                self._pipeline = pipeline(
                    "text-generation",
                    model=self._model_name,
                )
            except ModuleNotFoundError:
                logger.info(
                    "HuggingFace; transformers.pipeline not found. Install 'transformers' to make use of this feature."
                )
                self._pipeline = None
            except Exception:
                logger.exception("Could not create pipeline.")
                # If HF model loading fails, we log/ignore and rely on template mode.
                self._pipeline = None

    def generate(self, data: ParsedMedicalData, **kwargs) -> str:
        """Generate a German medical narrative from parsed medical data."""
        if self._pipeline is not None:
            prompt = self._build_prompt(data)
            logger.info("Model prompt:\n%s", prompt)
            # TODO: Make default settings customizable
            outputs = self._pipeline(
                prompt,
                max_new_tokens=200,
                min_new_tokens=10,
                # do_sample=True,
                num_return_sequences=1,
                num_beams=1,
                length_penalty=-0.05,  # encourage shorter outputs
                # stop_strings=["Anamnese:"], # avoid repetition if model echoes
                **kwargs,
            )

            text = outputs[0]["generated_text"]
            return text.strip()

        # Fallback: simple deterministic German template using minimal info.
        logger.info("No pipeline provided, falling back to default template output.")
        return self._fallback_template(data)

    def _build_prompt(self, data: ParsedMedicalData) -> str:
        """Construct a German prompt from the parsed data for HF models."""
        logger.debug("Using prompt builder %r", self._prompt_builder)
        return self._prompt_builder.build(data)

    def _fallback_template(self, data: ParsedMedicalData) -> str:  # noqa: ARG002
        """Very simple German narrative placeholder.

        This should be replaced with richer rule-based or ML-based logic
        as the project evolves.
        """
        # In a real implementation, you would traverse data.raw.item and
        # construct sections like "Aktuelle Beschwerden", "Vorerkrankungen", etc.
        return (
            "Anamnesebericht (automatisch generiert)\n\n"
            "Die vorliegenden Angaben basieren auf einem elektronisch ausgefüllten "
            "Fragebogen im FHIR-Format (QuestionnaireResponse). Eine detaillierte "
            "Strukturanalyse der Antworten ist in diesem Prototypen noch eingeschränkt.\n\n"
            "Bitte prüfen Sie die einzelnen Antworten im Fragebogen und ergänzen Sie "
            "den Bericht gegebenenfalls manuell."
        )


# Singleton-style default generator that the API layer can reuse
_default_generator: Optional[AnamnesisTextGenerator] = None


def get_default_generator() -> AnamnesisTextGenerator:
    global _default_generator
    if _default_generator is None:
        _default_generator = AnamnesisTextGenerator(prompt_builder=FHIRtoPrompt())
    return _default_generator
