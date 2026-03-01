from __future__ import annotations

from typing import NamedTuple
from enum import Enum

PreprocessorOutput = "str | dict[str, str]"
"""Output of a `IAnamnesisTextPreprocessor`"""


class QuestionAnswerPair(NamedTuple):
    question: str
    answer: str


class Strings(str, Enum):
    NO_ANSWER = "Keine Angabe"
    NO_ANSWER_PROVIDED = "Keine Angabe gemacht"
    QUESTION = "Frage"
    ANSWER = "Antwort"
    NEXT_ANSWER = " & weitere Antwort"
    """When providing multiple answers to the same question, this delimiter is used to separate them."""

    END_OF_QUESTION_ANSWER = "|"
    NEXT_QUESTION_DELIMITER = END_OF_QUESTION_ANSWER + "\n"
    ANSWER_DELIMITER = "; "
    DELIMITER = ": "

    PROMPT_END = "<|endofprompt|>"

    # Boolean answers
    YES = "Ja"
    NO = "Nein"
