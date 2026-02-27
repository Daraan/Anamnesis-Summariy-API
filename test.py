"""Simple helper script to post sample inputs to the local API."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List

import requests

DEFAULT_ENDPOINT = "http://127.0.0.1:8000/api/anamnese"


def load_cases(path: Path) -> List[Dict[str, Any]]:
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, list):
        raise ValueError("input.json must contain a JSON array")

    return data


def normalize_payload(entry: Dict[str, Any]) -> Dict[str, Any]:
    questionnaire = entry.get("questionnaireResponse")

    if isinstance(questionnaire, str):
        questionnaire = json.loads(questionnaire)

    return {
        "gender": entry["gender"],
        "questionnaireResponse": questionnaire,
    }


def post_case(payload: Dict[str, Any], endpoint: str) -> Dict[str, Any]:
    response = requests.post(endpoint, json=payload, timeout=30)
    response.raise_for_status()
    return response.json()


def main() -> None:
    parser = argparse.ArgumentParser(description="Post sample QuestionnaireResponses to the API")
    parser.add_argument(
        "--endpoint",
        default=DEFAULT_ENDPOINT,
        help=f"API endpoint URL (default: {DEFAULT_ENDPOINT})",
    )
    parser.add_argument(
        "--input",
        default="input.json",
        help="Path to the JSON file containing sample payloads",
    )
    parser.add_argument(
        "case",
        nargs="?",
        default="all",
        help="Either 'all' (default) or a 1-based index of the case to send",
    )
    args = parser.parse_args()

    path = Path(args.input)
    cases = load_cases(path)

    if args.case.lower() == "all":
        selected = list(enumerate(cases, start=1))
    else:
        try:
            index = int(args.case)
        except ValueError as exc:
            raise SystemExit("case must be 'all' or a positive integer") from exc

        if index <= 0 or index > len(cases):
            raise SystemExit(f"case index must be between 1 and {len(cases)}")

        selected = [(index, cases[index - 1])]

    for idx, entry in selected:
        payload = normalize_payload(entry)
        print(f"\nSending case {idx} to {args.endpoint}...")
        try:
            result = post_case(payload, args.endpoint)
        except requests.HTTPError as exc:
            print(f"Request failed (HTTP {exc.response.status_code}): {exc.response.text}")
            continue
        except Exception as exc:  # pragma: no cover - simple helper script
            print(f"Request failed: {exc}")
            continue

        print("Response:")
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
