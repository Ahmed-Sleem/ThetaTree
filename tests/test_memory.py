"""Q: Does the memory object store radii once, at write time, and keep order?"""
import pytest
from thetatree import ThetaTreeMemory


def _mem():
    m = ThetaTreeMemory(m0=2)
    m.add("a", 1, "one two three", raw=0.0, vector=[1.0, 0.0])
    m.add("b", 1, "four five", raw=1.0, vector=[0.0, 1.0])
    m.add("c", 1, "six", raw=2.0, vector=[0.7, 0.7])
    return m


def test_radius_is_fixed_when_later_messages_arrive():
    # Q: does adding a message change the radius already stored for an older one?
    m = _mem()
    before = list(m.radii)
    m.add("d", 2, "seven eight nine ten", raw=-5.0, vector=[0.0, 1.0])
    assert m.radii[:3] == before


def test_rejects_out_of_order_session_and_duplicate_id():
    # Q: does the memory refuse an out-of-order session or a duplicate id?
    m = _mem()
    m.add("d", 2, "x", raw=0.0, vector=[1.0, 0.0])
    with pytest.raises(ValueError):
        m.add("e", 1, "late", raw=0.0, vector=[1.0, 0.0])
    with pytest.raises(ValueError):
        m.add("a", 2, "dup", raw=0.0, vector=[1.0, 0.0])


def test_budget_is_never_exceeded():
    # Q: does retrieval stay inside the word budget?
    m = _mem()
    ids = m.retrieve([1.0, 0.0], budget_words=3, lam=0.5)
    used = sum(m.words[m.ids.index(i)] for i in ids)
    assert used <= 3


def test_lambda_zero_is_flat_cosine_ranking():
    # Q: with lam = 0, is the order the plain cosine order?
    m = _mem()
    assert m.retrieve([0.0, 1.0], budget_words=2, lam=0.0)[0] == "b"
