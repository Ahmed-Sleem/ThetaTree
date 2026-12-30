"""Q: Are recall and Spearman correct on hand-checked cases?"""
import math
import pytest
from thetatree.metrics import recall_any_at_budget, spearman


def test_recall_any_hand_example():
    # Q: 3 probes; the share with at least one evidence item selected.
    sel = [["a", "x"], ["b"], ["y"]]
    ev = [["a"], ["c"], ["z"]]
    assert recall_any_at_budget(sel, ev) == pytest.approx(1 / 3)
    ev2 = [["a"], ["b"], ["y"]]          # all three probes hit
    assert recall_any_at_budget(sel, ev2) == pytest.approx(1.0)
    ev3 = [["q"], ["b"], ["y"]]          # two of three probes hit
    assert recall_any_at_budget(sel, ev3) == pytest.approx(2 / 3)


def test_spearman_perfect_and_reversed():
    # Q: does Spearman give +1 for the same order and -1 for the reversed order?
    assert spearman([1, 2, 3, 4], [10, 20, 30, 40]) == pytest.approx(1.0)
    assert spearman([1, 2, 3, 4], [4, 3, 2, 1]) == pytest.approx(-1.0)


def test_spearman_handles_ties_and_constant_input():
    # Q: with ties, is the rank average used; with a constant side, is NaN returned?
    assert spearman([1, 1, 2, 3], [1, 2, 3, 4]) == pytest.approx(0.9486832980505138)
    assert math.isnan(spearman([1, 1, 1], [1, 2, 3]))


def test_spearman_matches_scipy_on_random_data():
    # Q: does our Spearman agree with the reference implementation (test-only dependency)?
    scipy_stats = pytest.importorskip("scipy.stats")
    import random
    rng = random.Random(7)
    x = [rng.random() for _ in range(50)]
    y = [v + rng.gauss(0, 0.3) for v in x]
    assert spearman(x, y) == pytest.approx(scipy_stats.spearmanr(x, y).correlation, abs=1e-12)
