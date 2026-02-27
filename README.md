# Anamnese Generator API

FastAPI-basierte Referenzanwendung, die einen FHIR `QuestionnaireResponse` per REST-API entgegennimmt
und daraus einen deutschsprachigen medizinischen Anamnesetext generiert (Prototyp).

## Architektur

- **Input-Verarbeitung (FHIR)**: `app/services/fhir_parser.py` nutzt die Python-Bibliothek `fhir.resources`,
  um einen `QuestionnaireResponse` zu validieren und für weitere Verarbeitung aufzubereiten.
- **Textgenerierung**: `app/services/text_generation.py` kapselt die Erzeugung eines
  zusammenhängenden deutschen Anamnesetextes. Optional kann ein HuggingFace-Transformers-Modell
  über `settings.hf_model_name` eingebunden werden; ansonsten wird ein einfacher
  Platzhaltertext erzeugt.
- **REST-API**: `app/main.py` definiert die FastAPI-Anwendung, `app/api/routes.py` stellt den
  POST-Endpunkt `/api/anamnese` bereit.

## Installation

```bash
pip install -r requirements.txt
```

Hinweis: `transformers` und `torch` können je nach Plattform groß sein; bei Problemen können Sie
sie vorübergehend aus `requirements.txt` entfernen und nur mit dem Fallback-Textgenerator arbeiten.

## Starten des Servers

```bash
uvicorn app.main:app --reload
```

Der Dienst läuft dann standardmäßig unter `http://127.0.0.1:8000`.

## Beispiel-Request

```bash
curl -X POST "http://127.0.0.1:8000/api/anamnese" \
  -H "Content-Type: application/json" \
  -d '{
    "questionnaire_response": {
      "resource": {
        "resourceType": "QuestionnaireResponse",
        "status": "completed",
        "item": []
      }
    }
  }'
```

Die Antwort enthält ein JSON-Objekt der Form:

```json
{
  "text": "... generierter deutscher Anamnese-Text ..."
}
```

## Weiteres Vorgehen

- Erweiterung von `ParsedMedicalData` in `fhir_parser.py` um strukturierte Felder
  (aktuelle Beschwerden, Vorerkrankungen, Risikofaktoren, etc.).
- Regelbasierte oder ML-basierte Nutzung dieser Struktur in `AnamnesisTextGenerator`.
- Einbindung und Feintuning eines geeigneten deutschen HuggingFace-Modells.
