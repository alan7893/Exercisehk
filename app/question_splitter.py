import re
from typing import Iterable

from app.models import QuestionAnswer


QUESTION_MARKER = re.compile(
    r"(?im)^\s*(?:question|q|que)?\.?\s*(\d{1,3})(?:\s*[.)\:：-]|\s+)"
)


def split_question_answers(text: str) -> list[QuestionAnswer]:
    """Split OCR text into question-numbered answers.

    The splitter intentionally stays deterministic. If the OCR output does not
    contain recognizable question markers, the whole answer is returned as one
    item so the user still receives a DOCX instead of a failed job.
    """

    normalized = normalize_ocr_text(text)
    if not normalized:
        return []

    matches = list(QUESTION_MARKER.finditer(normalized))
    if not matches:
        return [QuestionAnswer(question_number="Unnumbered", answer_text=normalized)]

    questions: list[QuestionAnswer] = []
    for index, match in enumerate(matches):
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(normalized)
        answer = normalized[start:end].strip()
        if answer:
            questions.append(QuestionAnswer(question_number=match.group(1), answer_text=answer))

    return merge_duplicate_questions(questions)


def merge_duplicate_questions(questions: Iterable[QuestionAnswer]) -> list[QuestionAnswer]:
    merged: dict[str, list[str]] = {}
    order: list[str] = []

    for question in questions:
        key = question.question_number
        if key not in merged:
            merged[key] = []
            order.append(key)
        merged[key].append(question.answer_text)

    return [
        QuestionAnswer(question_number=number, answer_text="\n\n".join(parts).strip())
        for number in order
        for parts in [merged[number]]
        if "\n\n".join(parts).strip()
    ]


def normalize_ocr_text(text: str) -> str:
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    collapsed: list[str] = []
    previous_blank = False

    for line in lines:
        blank = not line.strip()
        if blank and previous_blank:
            continue
        collapsed.append(line)
        previous_blank = blank

    return "\n".join(collapsed).strip()
