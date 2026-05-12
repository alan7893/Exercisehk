# AGENTS.md

## Cursor Cloud specific instructions

### Overview

This is a FastAPI web application (Exam Paper Submission System) that performs OCR on uploaded student exam papers and generates `.docx` Word documents with question-by-question answers. See `README.md` for full feature details.

### System dependencies

- **Tesseract OCR** (`tesseract-ocr`, `tesseract-ocr-eng`) must be installed system-wide. The update script handles this.
- **Python 3.12** is the target runtime (per Dockerfile).

### Running the application

```bash
source .venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The app is then available at `http://localhost:8000`.

### Running tests

```bash
source .venv/bin/activate
PYTHONPATH=. pytest -v
```

`PYTHONPATH=.` is required because the project has no `pyproject.toml` / `setup.py` — the `app` package is imported directly from the workspace root.

### Dependency compatibility note

The `requirements.txt` does not pin versions. The code uses the legacy Starlette `TemplateResponse(name, context)` signature. Starlette 1.0+ removed that API. The update script pins `starlette<1.0.0` to maintain compatibility.

### Environment variables

Copy `.env.example` to `.env` for defaults. Key settings:
- `OCR_ENGINE=tesseract` (default, uses local Tesseract)
- `AI_REFINE_ENABLED=false` (AI cleanup is optional; requires an Ollama/vLLM endpoint)

No database or external services are required for core functionality.
