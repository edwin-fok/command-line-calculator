import pytest
from calculator import tokeniser, Parser


def evaluate(text):
    return Parser(tokeniser(text)).parse()


@pytest.mark.parametrize("text, expected", [
    pytest.param("2", 2, id="single_number"),
    pytest.param("(2)", 2, id="bracketed_number"),
    pytest.param("1 + 2 + 3", 6, id="chained_addition"),
    pytest.param("0.5 + 0.5", 1.0, id="decimal_addition"),
    pytest.param("1 * 0.5", 0.5, id="decimal_multiplication"),
    pytest.param("2 + 3 * 4", 14, id="precedence"),
    pytest.param("2 * (3 * 4)", 24, id="nested_multiplication"),
    pytest.param("10 / 2 - 1", 4.0, id="division_then_subtraction"),
    pytest.param("((1 + 2) * 3)", 9, id="nested_brackets"),
    pytest.param("-(-(3))", 3, id="double_negative_brackets"),
    pytest.param("-3 * -2", 6, id="negative_times_negative"),
    pytest.param("-3 * 2", -6, id="negative_times_positive"),
    pytest.param("10 - 3 - 2", 5, id="left_to_right_subtraction"),
])
def test_valid_expressions(text, expected):
    assert evaluate(text) == expected


def test_division_by_zero():
    with pytest.raises(ZeroDivisionError):
        evaluate("4 / 0")


def test_tokeniser_negative_before_bracket():
    assert tokeniser("-(2)") == ["NEGATIVE", "LPAREN", "NUMBER(2)", "RPAREN"]


@pytest.mark.parametrize("text", [
    pytest.param("2 *", id="trailing_operator"),
    pytest.param("2 ** 2", id="double_multiply"),
    pytest.param("(2 + 3", id="missing_closing_bracket"),
    pytest.param("2 + 3)", id="extra_closing_bracket"),
    pytest.param("()", id="empty_brackets"),
    pytest.param("2 3", id="missing_operator"),
    pytest.param("2 + {3", id="invalid_character"),
    pytest.param("", id="empty_input"),
    pytest.param("5 -", id="trailing_minus"),
    pytest.param("5 +-", id="operator_then_minus"),
])
def test_invalid_input(text):
    with pytest.raises(ValueError):
        evaluate(text)
