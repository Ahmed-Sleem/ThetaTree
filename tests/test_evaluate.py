"""Q: Do recall, bootstrap and paired statistics give the right answer on hand-made cases?"""
import pytest
from thetatree.evaluate import run_method, bootstrap_ci, paired_ci, mean


def _ctx():
    # Three messages: 2, 1 and 3 words. Recency at budget 3 takes only the newest (3 words).
    texts = ["a b", "c", "d e f"]
    vecs = [[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]]
    probes = [
        {"sample_id": "s", "question": "q", "qvec": [1.0, 0.0], "fold": "F1", "evidence_idx": [0]},
        {"sample_id": "s", "question": "q", "qvec": [1.0, 0.0], "fold": "F1", "evidence_idx": [2]},
        {"sample_id": "s", "question": "q", "qvec": [1.0, 0.0], "fold": "F1", "evidence_idx": [0, 2]},
    ]
    return {"texts": {"s": texts}, "vecs": {"s": vecs}, "probes": probes}


def test_recall_any_and_all_on_a_hand_case():
    # Q: under recency at budget 3, which probes count as hit (any) and fully hit (all)?
    rows = run_method("M0_recency", _ctx(), 3)
    assert [r["any"] for r in rows] == [0.0, 1.0, 1.0]   # probe 3 has message 2 selected
    assert [r["all"] for r in rows] == [0.0, 1.0, 0.0]   # probe 3 needs message 0 as well


def test_partial_hit_counts_as_any_not_all():
    # Q: a probe with evidence {0, 2} where only message 2 is selected: any = 1, all = 0.
    rows = run_method("M0_recency", _ctx(), 3)
    ctx = _ctx()
    ctx["probes"] = [ctx["probes"][2]]
    rows = run_method("M0_recency", ctx, 3)
    assert rows[0]["any"] == 1.0 and rows[0]["all"] == 0.0


def test_bootstrap_of_constant_values_is_that_value():
    # Q: does the bootstrap CI collapse onto the value when every probe has the same score?
    lo, hi = bootstrap_ci([0.5] * 20, n=200)
    assert lo == pytest.approx(0.5) and hi == pytest.approx(0.5)


def test_paired_difference_of_identical_methods_is_zero():
    # Q: is the paired difference of a method with itself exactly zero?
    d, lo, hi = paired_ci([1.0, 0.0, 1.0, 0.0], [1.0, 0.0, 1.0, 0.0], n=200)
    assert d == 0.0 and lo == 0.0 and hi == 0.0


def test_unknown_method_is_refused():
    # Q: does an unknown method name raise instead of running silently?
    with pytest.raises(ValueError):
        run_method("M9_nope", _ctx(), 3)
