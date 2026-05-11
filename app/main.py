from contextlib import asynccontextmanager
import re
from pathlib import Path
from uuid import uuid4

from fastapi import Depends, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.ai_client import OpenAICompatibleClient
from app.config import Settings, get_settings
from app.docx_writer import build_answer_docx
from app.ocr import OCRService, UnsupportedFileTypeError
from app.question_splitter import split_question_answers


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.output_dir.mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(title="Exam Paper Submission System", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


@app.get("/")
async def index(request: Request, settings: Settings = Depends(get_settings)):
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "settings": settings,
            "supported_types": "PDF, JPG, PNG, WEBP, TIFF, BMP",
        },
    )


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/submissions")
async def create_submission(
    file: UploadFile = File(...),
    use_ai_refine: bool = Form(False),
    settings: Settings = Depends(get_settings),
) -> FileResponse:
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(data) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"Upload is too large. Limit is {settings.max_upload_mb} MB.",
        )

    original_filename = file.filename or "submission"
    submission_id = uuid4().hex
    safe_name = _safe_filename(original_filename)
    saved_upload = settings.upload_dir / f"{submission_id}-{safe_name}"
    saved_upload.write_bytes(data)

    try:
        raw_text = await OCRService(settings).extract_text(
            filename=original_filename,
            content_type=file.content_type or "",
            data=data,
        )
    except UnsupportedFileTypeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"OCR failed: {exc}") from exc

    questions = split_question_answers(raw_text)
    if use_ai_refine or settings.ai_refine_enabled:
        questions = await OpenAICompatibleClient(settings).refine_question_answers(questions)

    docx_bytes = build_answer_docx(
        original_filename=original_filename,
        questions=questions,
        raw_text=raw_text,
    )
    output_path = settings.output_dir / f"{submission_id}-answers.docx"
    output_path.write_bytes(docx_bytes)

    return FileResponse(
        path=output_path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=f"{Path(safe_name).stem or 'submission'}-answers.docx",
    )


def _safe_filename(filename: str) -> str:
    sanitized = re.sub(r"[^A-Za-z0-9._-]+", "-", Path(filename).name).strip(".-")
    return sanitized or "submission"
