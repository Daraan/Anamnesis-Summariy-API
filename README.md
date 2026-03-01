# Anamnesis Generator API

FastAPI‑based reference application that accepts a FHIR `QuestionnaireResponse` via a REST API
and generates a German medical anamnesis text (narrative summary).

---

## Quickstart

### 1. Environment & installation

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# App + Uvicorn + optional LLM stack
pip install .[server,llm]
```

### 2. Start the API server

```bash
uvicorn fhir_report.main:app --reload
```

The service will be available at `http://127.0.0.1:8000` with the main endpoint
`POST /api/anamnese`.

Note: On the first start, a HuggingFace model may be downloaded
(configured in `fhir_report/core/config.py`).

### 3. Simple tests with `python test.py`

In a second terminal (with the virtual environment activated):

```bash
python test.py 1      # send the first sample case
python test.py all    # send all cases from tests/input.json
```

The helper script `test.py` reads sample payloads from `tests/input.json`
and posts them to `http://127.0.0.1:8000/api/anamnese`. The responses are printed
in a human‑readable form on the console.

---

## Project structure (overview)

```text
.
├── fhir_report/
│   ├── main.py                 # FastAPI app factory, router wiring, model download
│   ├── _load_model.py          # Helper to download the HF model
│   ├── core/
│   │   ├── config.py           # Central settings (model name, debug flag, timeouts)
│   │   └── types.py            # Small shared type helpers
│   ├── frontend/
│   │   ├── api/routes.py       # REST endpoint /api/anamnese
│   │   └── models/
│   │       └── questionnaire_response.py  # Pydantic request/response models
│   └── services/
│       ├── fhir_parser.py      # ParsedMedicalData: FHIR → internal representation
│       └── output/
│           ├── text_preprocessing.py  # Prompt construction from FHIR data
│           └── text_generation.py     # AnamnesisTextGenerator (HF or fallback mode)
├── tests/
│   ├── input.json              # Sample request payloads
│   └── test_app.py             # Basic API tests / experiments
└── test.py                     # CLI helper posting cases from tests/input.json
```

---

## Architecture

- **Input processing (FHIR)**: `fhir_report/services/fhir_parser.py` uses the
  `fhir.resources` library to validate a `QuestionnaireResponse` and convert it into
  the internal `ParsedMedicalData` model.
- **Text generation**: `fhir_report/services/output/text_generation.py` encapsulates
  the generation of the German anamnesis text. If a HuggingFace model is configured,
  it is used via `transformers.pipeline`; otherwise a deterministic fallback text
  generator is used.
- **REST API**: `fhir_report/main.py` creates the FastAPI application and mounts the
  router from `fhir_report/frontend/api/routes.py`. The router exposes the POST
  endpoint `/api/anamnese`, which accepts an `AnamnesisRequest` and returns an
  `AnamnesisResponse`.

---

## Example request

See `tests/input.json` for example payloads.

The response is a JSON object of the form:

```json
{
  "text": "... generated German anamnesis text ...",
  "_debug": {
    "prompt": "...",
    "model": "..."
  }
}
```

The optional `_debug` field is only present when `settings.debug` is enabled
and can be used to inspect the constructed prompt and model configuration.

---

## Possible next steps

- Select a fitting German‑language or multilingual model.
- Possibly finetune a model on German medical text (if a suitable one is not available off‑the‑shelf) or finetune on the specific prompt style (Avoid concrete terms to avoid hallucinations).
- Improve the prompt engineering and preprocessing logic to better extract and structure the relevant information from the FHIR data.
