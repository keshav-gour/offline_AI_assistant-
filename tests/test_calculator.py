import pytest

from arc_engine.offline_tools.calculator import calculate


@pytest.mark.parametrize(
    "question,expected",
    [
        ("25 multiplied by 89", "2225"),
        ("500 + 250", "750"),
        ("100 divided by 4", "25.0"),
        ("12 * 12", "144"),
        ("100 - 25", "75"),
        ("10 % 3", "1"),
        ("-5 + 10", "5"),
        ("2.5 * 4", "10.0")
    ]
)
def test_calculations(question, expected):
    result = calculate(question)
    assert result["success"] is True
    assert result["answer"] == expected


def test_division_by_zero():
    result = calculate("10 / 0")
    assert result["success"] is False


def test_non_math_question():
    assert calculate("Explain machine learning") is None


def test_unsupported_expression():
    assert calculate("2 + 3 * 4") is None


def test_malicious_input():
    assert calculate("__import__('os')") is None
