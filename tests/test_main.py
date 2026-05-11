from app.main import _safe_filename


def test_safe_filename_strips_path_and_unsafe_characters():
    assert _safe_filename("../../student answer #1.pdf") == "student-answer-1.pdf"


def test_safe_filename_has_fallback():
    assert _safe_filename("///") == "submission"
