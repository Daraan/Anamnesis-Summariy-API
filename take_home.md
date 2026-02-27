# Take-Home Coding Task: Medical Anamnesis from FHIR Data

## Overview

Welcome!

This take-home task is designed to assess your ability to:

- Work with healthcare data formats (FHIR)
- Parse structured data
- Design a small REST API
- Generate coherent medical narratives

You are welcome and encouraged to use AI tools (e.g., GitHub Copilot, ChatGPT, Claude, etc.) to assist you throughout this task.

**Task Deadline:** Thursday, 26/02/2026, 18:00pm

---

## Background

In medical settings, an **Anamnese** (medical history) is a comprehensive narrative that summarizes:

- A patient's medical history  
- Current complaints  
- Risk factors  
- Other relevant information  

This narrative is typically written by physicians based on structured questionnaire responses collected during patient intake.

Your task is to build a Python application that:

1. Reads a FHIR `QuestionnaireResponse` via a FastAPI-based REST API  
2. Parses and extracts relevant medical information  
3. Generates a coherent German medical narrative text (Anamnese)

---

## Task Requirements


### 1. Input Processing

#### Input Format

The API should accept a JSON body containing:

- `gender`: Patient gender (`"männlich"` or `"weiblich"`)
- `questionnaireResponse`: A FHIR `QuestionnaireResponse` object (R4 specification)


#### What We Expect You To Do

- Use the official FHIR Python library (`fhir.resources`) to parse the `QuestionnaireResponse`
- Extract all questionnaire items and their answers
- Generate an Anamnese based on the input data

### 2. FastAPI REST Application

You are required to build a **FastAPI-based REST application**.

#### Minimum Requirements

- Create a `POST` endpoint (e.g., `/anamnese`)
- Accept the JSON structure described above
- Return a structured JSON response containing:
  - The generated anamnesis text
  - Any additional structured information you consider relevant

### 2. Text Generation

Generate a coherent medical narrative in German that:

- Uses proper medical terminology  
- Writes in **Konjunktiv I** (subjunctive mood) for patient-reported information  

Example:  
"Der Patient berichtet, die Beschwerden bestünden seit zwei Wochen."

- Flows naturally as prose (not bullet points)
- Includes all relevant information from the questionnaire
- Uses gender-appropriate language based on the `gender` field
- Is medically accurate and professional

Note:  
You may use AI tools (e.g., OpenAI API, Claude API, or local models) to generate the narrative text.

---

## Technical Requirements

### Required

- Python 3.9+
- FastAPI
- `fhir.resources`
- `pydantic` (if helpful)

### Optional

- OpenAI API / Claude API / other LLM APIs
- Any other Python standard libraries
- Docker (optional but appreciated)

---

## Sample Input

You will receive an example input JSON similar to the one below:

```json
{
  "gender": "männlich",
  "questionnaireResponse": {
    "resourceType": "QuestionnaireResponse",
    "id": "2c2c30f8-95d0-4656-a916-c82b4bdcd112",
    "status": "completed",
    "item": [
      {
        "linkId": "2",
        "text": "Aufnahme",
        "item": [
          {
            "linkId": "2.1",
            "text": "Vorstellung",
            "answer": [{"valueString": "notfallmäßig"}]
          }
        ]
      },
      {
        "linkId": "1",
        "text": "Anamnese/Beschwerden",
        "item": [
          {
            "linkId": "1.1",
            "text": "Vorstellung",
            "answer": [{"valueString": "notfallmäßig"}]
          },
          {
            "linkId": "1.2",
            "item": [
              {
                "linkId": "1.2.1",
                "text": "Leitsymptom?",
                "answer": [{"valueString": "Oberbauchschmerz"}]
              },
              {
                "linkId": "1.2.2",
                "text": "Seit wann?",
                "answer": [{"valueDate": "2024-05-09"}]
              }
            ]
          }
        ]
      }
    ]
  }
}
```

(The real example will contain more nested items and different answer types.)

---

## Evaluation Criteria

1. **Data Handling & Interpretation (30%)**  
2. **API Design & Structure (25%)**  
3. **Text Quality (25%)**  
4. **Code Quality (15%)**  
5. **Testing & Reliability (5%)**

---

## Submission

Kindly submit the code as a **public GitHub repository**, including the following components:

- Source code  
- `README.md`  
- Example output generated from the sample input  
- Tests (if implemented)

If you have questions about assumptions, feel free to document them in your README.

---

We look forward to your solution 🚀