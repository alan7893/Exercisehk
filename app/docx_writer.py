from datetime import UTC, datetime
from io import BytesIO

from docx import Document

from app.models import QuestionAnswer


def build_answer_docx(
    *,
    original_filename: str,
    questions: list[QuestionAnswer],
    raw_text: str,
) -> bytes:
    document = Document()
    document.add_heading("OCR Answer Extraction", level=1)
    document.add_paragraph(f"Source file: {original_filename}")
    document.add_paragraph(f"Generated at: {datetime.now(UTC).strftime('%Y-%m-%d %H:%M:%S UTC')}")

    if questions:
        document.add_heading("Question-by-question answers", level=2)
        for answer in questions:
            document.add_heading(f"Question {answer.question_number}", level=3)
            _add_multiline_paragraph(document, answer.answer_text)
    else:
        document.add_paragraph("No text was extracted from the upload.")

    document.add_page_break()
    document.add_heading("Raw OCR text", level=2)
    _add_multiline_paragraph(document, raw_text or "No raw OCR text available.")

    output = BytesIO()
    document.save(output)
    return output.getvalue()


def _add_multiline_paragraph(document: Document, text: str) -> None:
    for block in text.split("\n\n"):
        paragraph = document.add_paragraph()
        for index, line in enumerate(block.splitlines() or [""]):
            if index:
                paragraph.add_run().add_break()
            paragraph.add_run(line)
