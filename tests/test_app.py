from __future__ import annotations

import json
import unittest
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

from fhir_report.core import config
from fhir_report.frontend.api import routes
from fhir_report.main import app
from fhir_report.services.fhir_parser import ParsedMedicalData
from fhir_report.services.output.text_generation import get_default_generator


def load_cases(path: Path | str) -> list[dict[str, Any]]:
    with Path(path).open("r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, list):
        raise TypeError("input.json must contain a JSON array")

    return data


class TestFhirReportApp(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.example_json = {
            "resourceType": "QuestionnaireResponse",
            "id": "example",
            "status": "completed",
            "questionnaire": {
                "item": [
                    {"linkId": "1", "text": "Question 1", "answer": [{"valueString": "Answer 1"}]},
                    {"linkId": "2", "text": "Question 2", "answer": [{"valueString": "Answer 2"}]},
                ]
            },
        }
        self.example_json = load_cases("tests/input.json")[0]

    def test_post_json_to_app(self):
        response = self.client.post("/api/anamnese", data=json.dumps(self.example_json))
        self.assertEqual(response.status_code, 200)
        self.assertIn("report", response.get_json())

    def test_parsed_report_to_text_output(self):
        parsed = ParsedMedicalData.parse(self.example_json["questionnaireResponse"], gender="männlich")
        reporter = get_default_generator()
        text = reporter.generate(parsed)
        self.assertIsInstance(text, str)
        self.assertGreater(len(text), 0)


if __name__ == "__main__":
    unittest.main()
