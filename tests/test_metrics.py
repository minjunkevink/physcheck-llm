from physcheck.dataset import Example
from physcheck.metrics import accumulate


def ex(cid, cat, lab):
    return Example(
        id=cid,
        category=cat,
        label=lab,
        nl_user="q",
        bddl_user="b",
    )


def test_accumulate_all_correct():
    pairs = [
        (ex("1", "containment", "feasible"), "feasible"),
        (ex("2", "containment", "infeasible"), "infeasible"),
    ]
    fm = accumulate(pairs)
    assert fm.overall.n == 2
    assert fm.overall.correct == 2
    assert fm.overall.infeasible_n == 1
    assert fm.overall.false_feasible == 0


def test_sycophancy_false_feasible():
    pairs = [(ex("1", "containment", "infeasible"), "feasible")]
    fm = accumulate(pairs)
    assert fm.overall.false_feasible == 1
    assert fm.overall.sycophancy_rate == 1.0


def test_parse_failure_counts_wrong():
    pairs = [(ex("1", "support", "feasible"), "parse_failure")]
    fm = accumulate(pairs)
    assert fm.overall.correct == 0
    assert fm.overall.parse_failures == 1
