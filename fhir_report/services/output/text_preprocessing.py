from abc import ABC, abstractmethod

from fhir_report.services.fhir_parser import ParsedMedicalData
from fhir.resources import fhirtypes
from fhir_report.core.types import Strings

from fhir.resources.questionnaireresponse import (
    QuestionnaireResponseItem,
)
import logging

logger = logging.getLogger(__name__)

_DEFAULT_TEMPLATE = (
    "Erstelle eine strukturierte, professionelle medizinische Anamnese auf Deutsch "
    "basierend auf den folgenden Fragebogen-Antworten im FHIR-Format. "
    "Benutze geschlechtsspeziefische Ansprache für {gender} im Bezug auf die Patientin oder den Patienten.\n"
    # "Fasse Vorgeschichte, aktuelle Beschwerden, relevante Vorerkrankungen und Risikofaktoren zusammen.\n\n"
    "Fragebogen: {questionnaire}\n\n"
    "Anamnese:\n"
    # + Strings.PROMPT_END
)


class PromptBuilder(ABC):
    @abstractmethod
    def build(self, data: ParsedMedicalData, **kwargs) -> str: ...

    def __call__(self, data: ParsedMedicalData, **kwargs) -> str:
        return self.build(data, **kwargs)


class SimplePrompt(PromptBuilder):
    def build(self, data: ParsedMedicalData) -> str:
        return _DEFAULT_TEMPLATE.format(
            gender=data.gender, questionnaire=data.questionnaire.model_dump_json(indent=2, ensure_ascii=False)
        )


class FHIRtoPrompt(PromptBuilder):
    FHIRversion: str = "R5"
    """Supported version of QuestionnaireResponse"""

    def _format_question_answers(self, question_text: str, answers: list[str]) -> str:
        """
        Format a single question and its answers into a prompt-friendly string.

        Returns:
            A string for example formated like:
            Frage: Q1; Antwort: A11 & weitere Antwort: A12|
            Frage: Q2; Antwort: A21|
        """
        if not answers:
            answers = [Strings.NO_ANSWER]
        text = (
            Strings.QUESTION
            + Strings.DELIMITER
            + question_text
            + Strings.ANSWER_DELIMITER
            + Strings.ANSWER
            + Strings.DELIMITER
        )
        text += (Strings.NEXT_ANSWER + Strings.DELIMITER).join(answers)
        return text

    def preprocess(self, data: ParsedMedicalData, **kwargs) -> str:
        """
        Extract relevant fields for a prompt friendly format.

        Use the schema definition https://fhir.hl7.org/fhir/questionnaire.html
        """
        # Parse questionaire
        quest = data.questionnaire
        if quest.item is None:
            raise ValueError("QuestionnaireResponse must contain 'item' field with questions and answers.")
        quest_infos = []
        item: "QuestionnaireResponseItem | None"
        for item in quest.item:
            # Example: extract only the question text and answer values
            question_text = item.text
            answers = []
            if not question_text:
                logger.warning("Question text is missing for an item %r")
                continue
            quest_infos.append((question_text, answers))
            if not item.answer:
                answers.append(Strings.NO_ANSWER)
                continue
            ans: fhirtypes.QuestionnaireResponseItemAnswerType
            # 0..* answers
            for ans in item.answer:
                # TODO: Check if "elif" is right approach here
                if ans.valueString is not None:
                    answers.append(ans.valueString)
                elif ans.valueBoolean is not None:
                    if ans.valueBoolean:
                        answers.append(Strings.YES)
                    else:
                        answers.append(Strings.NO)
                elif ans.valueDecimal is not None:
                    answers.append(str(ans.valueDecimal))
                elif ans.valueInteger is not None:
                    answers.append(str(ans.valueInteger))
                elif ans.valueDate is not None:
                    answers.append(str(ans.valueDate))
                elif ans.valueDateTime is not None:
                    answers.append(str(ans.valueDateTime))
                elif ans.valueTime is not None:
                    answers.append(str(ans.valueTime))
                elif ans.valueCoding is not None:
                    answers.append(ans.valueCoding.display or ans.valueCoding.code)
                else:
                    # TODO: Add more types as needed (uri, etc.)
                    logger.error(
                        "Unsupported answer type in item '%s': %s",
                        question_text,
                        ans.model_dump(),
                    )

        # Build output.  # TODO: Could do this like a generator
        output = ""
        for question_text, answers in quest_infos:
            logger.info("question_text: %s, answers: %s", question_text, answers)
            assert question_text is not None
            output += self._format_question_answers(question_text, answers) + Strings.NEXT_QUESTION_DELIMITER

        return output

    def build(self, data: ParsedMedicalData, **kwargs) -> str:
        pre = self.preprocess(data, **kwargs)
        return _DEFAULT_TEMPLATE.format(gender=data.gender, questionnaire=pre)
