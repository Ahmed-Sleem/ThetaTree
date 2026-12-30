"""Q: Are scoring and the greedy word budget correct on hand-checked cases?"""
import pytest
from thetatree.retrieve import cosine, score_messages, select_by_budget


def test_cosine_hand_values():
    # Q: are cosine values right for orthogonal, equal and zero vectors?
    assert cosine([1, 0], [0, 1]) == pytest.approx(0.0)
    assert cosine([2, 2], [1, 1]) == pytest.approx(1.0)
    assert cosine([0, 0], [1, 1]) == 0.0


def test_score_adds_lambda_times_radius():
    # Q: is the score exactly cosine + lam * radius?
    s = score_messages([1, 0], [[1, 0], [0, 1]], [0.2, 0.9], lam=0.5)
    assert s == pytest.approx([1.0 + 0.1, 0.0 + 0.45])


def test_budget_greedy_stops_at_first_misfit():
    # Q: does selection stop at the first message that does not fit?
    scores = [0.9, 0.8, 0.7]
    words = [5, 6, 1]           # budget 10: take 5, then 6 does not fit -> stop
    assert select_by_budget(scores, words, 10) == [0]


def test_ties_prefer_earlier_message():
    # Q: on equal scores, is the earlier message chosen first?
    assert select_by_budget([0.5, 0.5], [1, 1], 1) == [0]


def test_rejects_bad_inputs():
    # Q: are length mismatches and negative budgets refused?
    with pytest.raises(ValueError):
        select_by_budget([1.0], [1, 2], 5)
    with pytest.raises(ValueError):
        select_by_budget([1.0], [1], -1)
