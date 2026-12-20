# Medical Claim Processing System

A FastAPI service that extracts, classifies, and validates medical claim documents.
It supports local PDF text extraction and optional OpenAI-powered classification and
structured field extraction.

## Features

- Async FastAPI endpoints and concurrent document processing
- PDF text extraction with `pypdf`
- Optional OpenAI document classification and parsing
- Pydantic response and validation models
- Bill/discharge date consistency checks
- Docker support with a non-root runtime user
- Focused API and agent tests

## Requirements

- Python 3.11+
- An optional `OPENAI_API_KEY`

## Run locally

```bash
python -m pip install -r requirements.txt
uvicorn main:app --reload
```

OpenAPI documentation is available at `http://localhost:8000/docs`.

## Configuration

| Variable | Default | Description |
| --- | --- | --- |
| `OPENAI_API_KEY` | unset | Enables OpenAI classification and extraction |
| `OPENAI_MODEL` | `gpt-4o-mini` | OpenAI model used for agents |
| `MAX_UPLOAD_SIZE_BYTES` | `10485760` | Maximum upload size |

When no API key is configured, filename-based classification and local PDF extraction
remain available.

## API

### `GET /health`

Returns service health.

### `POST /process-claim`

Accepts one or more PDF uploads.

```bash
curl -X POST http://localhost:8000/process-claim \
  -F "files=@bill.pdf" \
  -F "files=@discharge-summary.pdf"
```

The response contains extracted documents, validation findings, and an approved or
rejected claim decision.

## Project structure

```text
app/
  api/                 HTTP routes
  core/                Configuration
  schemas/             Pydantic models
  services/            Agents and processing pipeline
  utils/               File helpers
tests/                 API and validation tests
main.py                Backward-compatible ASGI entry point
Dockerfile             Container build
requirements.txt       Python dependencies
```

## Tests

```bash
pytest -q
```
