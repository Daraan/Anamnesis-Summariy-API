from typing import Optional

from ..core.config import settings as _default_settings
from .fhir_parser import ParsedMedicalData


class TextGenerationError(Exception):
    pass


class AnamnesisTextGenerator:
    """Abstraction around the underlying German text generation model.

    For now this implementation prefers a HuggingFace transformers model
    if configured, but falls back to a deterministic template-based text
    so the system works out of the box.
    """

    def __init__(self, model_name: Optional[str] = None):
        self.model_name = model_name or _default_settings.hf_model_name
        self._pipeline = None

        if self.model_name:
            try:
                from transformers import pipeline  # type: ignore

                self._pipeline = pipeline(
                    "text-generation",
                    model=self.model_name,
                )
            except Exception:
                # If HF model loading fails, we log/ignore and rely on template mode.
                self._pipeline = None

    def generate(self, data: ParsedMedicalData) -> str:
        """Generate a German medical narrative from parsed medical data."""

        if self._pipeline is not None:
            prompt = self._build_prompt(data)
            outputs = self._pipeline(prompt, max_new_tokens=200, num_return_sequences=1)
            text = outputs[0]["generated_text"]
            return text.strip()

        # Fallback: simple deterministic German template using minimal info.
        return self._fallback_template(data)

    def _build_prompt(self, data: ParsedMedicalData) -> str:
        """Construct a German prompt from the parsed data for HF models."""

        # For now we only include very generic information; this is the hook
        # where detailed structured fields would be injected.
        return (
            "Erstelle eine strukturierte, professionelle medizinische Anamnese auf Deutsch "
            "basierend auf den folgenden Fragebogen-Antworten im FHIR-Format. "
            "Fasse Vorgeschichte, aktuelle Beschwerden, relevante Vorerkrankungen und Risikofaktoren zusammen.\n\n"
            f"Fragebogen (QuestionnaireResponse): {data.questionaire.model_dump_json(indent=2, ensure_ascii=False)}\n\n"
            "Anamnese:"
        )

    def _fallback_template(self, data: ParsedMedicalData) -> str:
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
        _default_generator = AnamnesisTextGenerator()
    return _default_generator
