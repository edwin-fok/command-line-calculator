import pytest
from calculator import BinOp, EXPONENT, Num, Parser, evaluate_node, print_tree, tokeniser


def evaluate(text):
    tree = Parser(tokeniser(text)).parse()
    return evaluate_node(tree)


@pytest.mark.parametrize("text, expected", [
    # Basic Operations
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
    # Modulo
    pytest.param("7 % 3", 1, id="basic_modulo"),
    pytest.param("10 % 5", 0, id="modulo_zero_remainder"),
    pytest.param("2 + 7 % 3", 3, id="modulo_before_addition"),
    pytest.param("10 * 3 % 4", 2, id="multiply_then_modulo"),
    pytest.param("10 % 4 * 2", 4, id="modulo_then_multiply"),
    # Exponents
    pytest.param("2 ^ 3", 8, id="basic_exponent"),
    pytest.param("2 ^ 3 ^ 2", 512, id="exponent_right_to_left"),
    pytest.param("2 * 3 ^ 2", 18, id="exponent_before_multiply"),
    pytest.param("(2 + 1) ^ 2", 9, id="bracketed_base"),
    pytest.param("4 ^ 0.5", 2.0, id="fractional_exponent"),
    # Both modulo and exponents
    pytest.param("5 % 3 ^ 2", 5, id="exponent_before_modulo"),
    # Grouping and negation
    pytest.param("8 / 2 ^ 2 / 2", 1.0, id="exponent_grouping"),
    pytest.param("-(2 + 3) * 4", -20, id="negated_bracket_expression"),
])
def test_valid_expressions(text, expected):
    assert evaluate(text) == expected


def test_division_by_zero():
    with pytest.raises(ZeroDivisionError):
        evaluate("4 / 0")


@pytest.mark.parametrize("text", [
    pytest.param("5 % 0", id="modulo_by_zero"),
    pytest.param("4 / (1 - 1)", id="division_by_zero_bracket"),
])
def test_zero_division(text):
    with pytest.raises(ZeroDivisionError):
        evaluate(text)


def test_overflow():
    with pytest.raises(ValueError):
        evaluate("2.5 ^ 10000")


def test_exponent_tree_shape():
    tree = Parser(tokeniser("2 ^ 3 ^ 2")).parse()

    assert isinstance(tree, BinOp)
    assert tree.op == EXPONENT
    assert isinstance(tree.left, Num)
    assert tree.left.value == 2
    assert isinstance(tree.right, BinOp)
    assert tree.right.op == EXPONENT
    assert isinstance(tree.right.left, Num)
    assert tree.right.left.value == 3
    assert isinstance(tree.right.right, Num)
    assert tree.right.right.value == 2


def test_tokeniser_negative_before_bracket():
    assert tokeniser("-(2)") == ["NEGATIVE", "LPAREN", "NUMBER(2)", "RPAREN"]


# Tree printing
@pytest.mark.parametrize("text, expected", [
    pytest.param(
        "2 + 3 * 4",
        "PLUS\n  Num(2)\n  MULTIPLY\n    Num(3)\n    Num(4)\n",
        id="precedence_tree",
    ),
    pytest.param(
        "-(2 + 3)",
        "Negation\n  PLUS\n    Num(2)\n    Num(3)\n",
        id="negation_tree",
    ),
    pytest.param(
        "2 ^ 3 ^ 2",
        "EXPONENT\n  Num(2)\n  EXPONENT\n    Num(3)\n    Num(2)\n",
        id="exponent_right_to_left_tree",
    ),
])
def test_print_tree(text, expected, capsys):
    tree = Parser(tokeniser(text)).parse()
    print_tree(tree, 0)
    assert capsys.readouterr().out == expected


@pytest.mark.parametrize("text", [
    pytest.param("2 *", id="trailing_operator"),
    pytest.param("2 ** 2", id="double_multiply"),
    pytest.param("2 ^^ 3", id="double_exponent"),
    pytest.param("(2 + 3", id="missing_closing_bracket"),
    pytest.param("2 + 3)", id="extra_closing_bracket"),
    pytest.param("()", id="empty_brackets"),
    pytest.param("2 3", id="missing_operator"),
    pytest.param("2 + {3", id="invalid_character"),
    pytest.param("", id="empty_input"),
    pytest.param("5 -", id="trailing_minus"),
    pytest.param("5 +-", id="operator_then_minus"),
    pytest.param("5 %", id="trailing_modulo"),
    pytest.param("% 5", id="leading_modulo"),
    pytest.param("5 %% 2", id="double_modulo"),
    pytest.param("2 ^", id="trailing_exponent"),
    pytest.param("^ 2", id="leading_exponent"),
    pytest.param("3 &^ 2", id="invalid_and_exponent_combo"),
    pytest.param("4 + %^ 2", id="invalid_modulo_exponent_combo"),
    pytest.param("7 * (&2 ^ 3)", id="invalid_bracketed_mixed_ops"),
])
def test_invalid_input(text):
    with pytest.raises(ValueError):
        evaluate(text)
