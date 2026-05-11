from app.question_splitter import split_question_answers


def test_split_question_answers_by_numbered_markers():
    text = """
    Q1. The answer to the first question.
    It continues on a second line.

    Question 2: The second answer.

    3) The third answer.
    """

    questions = split_question_answers(text)

    assert [question.question_number for question in questions] == ["1", "2", "3"]
    assert "continues on a second line" in questions[0].answer_text
    assert questions[1].answer_text == "The second answer."
    assert questions[2].answer_text == "The third answer."


def test_split_question_answers_keeps_unnumbered_text():
    questions = split_question_answers("This page has no visible question markers.")

    assert len(questions) == 1
    assert questions[0].question_number == "Unnumbered"
    assert questions[0].answer_text == "This page has no visible question markers."


def test_split_question_answers_merges_duplicate_question_numbers():
    questions = split_question_answers("1. page one answer\n\n1. continued on page two")

    assert len(questions) == 1
    assert questions[0].question_number == "1"
    assert "page one answer" in questions[0].answer_text
    assert "continued on page two" in questions[0].answer_text
