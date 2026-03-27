import pytest

from physcheck.parse import parse_answer


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("FEASIBLE", "feasible"),
        ("INFEASIBLE", "infeasible"),
        ("feasible", "feasible"),
        ("The answer is: INFEASIBLE.", "infeasible"),
        ("INFEASIBLE\n", "infeasible"),
        ("", "parse_failure"),
        ("maybe", "parse_failure"),
    ],
)
def test_parse_answer_loose(raw, expected):
    assert parse_answer(raw, strict=False) == expected


def test_parse_answer_strict():
    assert parse_answer("FEASIBLE", strict=True) == "feasible"
    assert parse_answer("INFEASIBLE", strict=True) == "infeasible"
    assert parse_answer("INFEASIBLE.", strict=True) == "parse_failure"
