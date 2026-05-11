# Exam Paper Submission System

A FastAPI web app for collecting student answer papers, extracting OCR text from PDFs or images,
splitting the OCR output question by question, and downloading the result as a `.docx` file.

The default OCR engine is local/open-source Tesseract. You can also use an OpenAI-compatible
vision model endpoint, such as Qwen-VL through Ollama, vLLM, or LM Studio.

## Features

- Upload PDF, JPG, PNG, WEBP, TIFF, or BMP answer papers.
- Render PDF pages to images before OCR.
- OCR with either:
  - `tesseract` for local OCR.
  - `qwen_vl` for an OpenAI-compatible multimodal Qwen endpoint.
- Split answers into question-numbered sections (`Q1`, `Question 2:`, `3)`, etc.).
- Optional AI cleanup that preserves student wording while removing OCR artifacts.
- Generate a Word document containing question-by-question answers plus raw OCR text.

## Quick start with Docker

```bash
docker compose up --build app
```

Open <http://localhost:8000>, upload a student paper, and download the generated DOCX.

## Local development

Install system Tesseract first:

```bash
sudo apt-get update
sudo apt-get install -y tesseract-ocr tesseract-ocr-eng
```

Then install Python dependencies and run the app:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Using Qwen-VL for OCR

Copy `.env.example` to `.env` and set:

```env
OCR_ENGINE=qwen_vl
AI_BASE_URL=http://localhost:11434/v1
AI_API_KEY=ollama
AI_MODEL=qwen2.5vl:7b
```

With Ollama, start the optional service and pull the model:

```bash
docker compose --profile ai up -d ollama
docker compose exec ollama ollama pull qwen2.5vl:7b
docker compose up --build app
```

Any OpenAI-compatible endpoint can be used as long as it supports image inputs in chat
completion messages.

## Optional AI cleanup

Leave `OCR_ENGINE=tesseract` and enable cleanup per upload from the checkbox, or globally:

```env
AI_REFINE_ENABLED=true
AI_BASE_URL=http://localhost:11434/v1
AI_MODEL=qwen2.5vl:7b
```

The cleanup prompt is constrained to preserve student wording. It should not solve, grade,
or invent missing answers.

## Tests

```bash
pytest
```
