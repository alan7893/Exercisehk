from dataclasses import dataclass


@dataclass(frozen=True)
class PageImage:
    """A rendered page or uploaded image ready for OCR."""

    filename: str
    content_type: str
    data: bytes


@dataclass(frozen=True)
class QuestionAnswer:
    question_number: str
    answer_text: str
