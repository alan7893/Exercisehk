from io import BytesIO

from docx import Document

from app.docx_writer import build_answer_docx
from app.models import QuestionAnswer


def test_build_answer_docx_contains_question_sections():
    docx_bytes = build_answer_docx(
        original_filename="student.pdf",
        questions=[
            QuestionAnswer(question_number="1", answer_text="First answer"),
            QuestionAnswer(question_number="2", answer_text="Second answer"),
        ],
        raw_text="Q1 First answer\nQ2 Second answer",
    )

    document = Document(BytesIO(docx_bytes))
    text = "\n".join(paragraph.text for paragraph in document.paragraphs)

    assert "Source file: student.pdf" in text
    assert "Question 1" in text
    assert "First answer" in text
    assert "Question 2" in text
    assert "Raw OCR text" in text
