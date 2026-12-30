"""Q: Does the NavTree rival (M2) build the tree the paper describes and respect the budget?"""
import math
import random
import pytest
from thetatree.navtree import NavTreeIndex, navtree_retrieve


def _data(n, seed=0, dim=8):
    rng = random.Random(seed)
    words = ["cat", "dog", "tanta", "moved", "march", "pizza", "work", "river"]
    texts = [" ".join(rng.choice(words) for _ in range(rng.randint(3, 12))) for _ in range(n)]
    vecs = [[rng.gauss(0, 1) for _ in range(dim)] for _ in range(n)]
    return texts, vecs


@pytest.mark.parametrize("n", [1, 2, 7, 8, 50])
def test_tree_has_2n_minus_1_nodes_and_log_depth(n):
    # Q: is the segment tree balanced: 2n-1 nodes and depth ceil(log2 n)?
    texts, vecs = _data(n)
    idx = NavTreeIndex(texts, vecs)
    assert idx.num_nodes == 2 * n - 1
    expected = math.ceil(math.log2(n)) if n > 1 else 0
    assert idx.depth() == expected


def test_budget_never_exceeded_and_no_duplicates():
    # Q: does the walk plus tail-fill stay inside the word budget, with no repeats?
    texts, vecs = _data(60, seed=3)
    idx = NavTreeIndex(texts, vecs)
    for budget in [0, 5, 20, 60, 200, 10_000]:
        sel = idx.retrieve(vecs[7], "tanta moved march", budget)
        assert sum(idx.words[i] for i in sel) <= budget
        assert len(set(sel)) == len(sel)
        assert all(0 <= i < 60 for i in sel)


def test_deterministic_same_input_same_output():
    # Q: is the procedure deterministic (no randomness, no hidden state)?
    texts, vecs = _data(40, seed=5)
    a = navtree_retrieve(texts, vecs, vecs[2], "pizza work", 80)
    b = navtree_retrieve(texts, vecs, vecs[2], "pizza work", 80)
    assert a == b


def test_full_budget_returns_every_message():
    # Q: with a budget that fits everything, is every leaf emitted exactly once?
    texts, vecs = _data(25, seed=9)
    idx = NavTreeIndex(texts, vecs)
    sel = idx.retrieve(vecs[0], "cat", sum(idx.words))
    assert sorted(sel) == list(range(25))


def test_oversize_message_is_skipped_and_fill_continues():
    # Q: when a message does not fit, is it skipped while smaller messages still fill the budget?
    texts = ["word " * 100] + ["short note"] * 6
    vecs = [[1.0, 0.0]] + [[0.0, 1.0]] * 6
    sel = NavTreeIndex(texts, vecs).retrieve([1.0, 0.0], "word", 10)
    assert 0 not in sel
    assert len(sel) >= 1


def test_rare_exact_term_found_with_zero_query_vector():
    # Q: does the lexical (BM25) part of the fused score find an exact rare term
    #    when the dense query carries no signal?
    texts = ["we talked about pizza", "the river was calm", "zebra crossing on march",
             "work was busy", "the cat slept", "dog walked", "tea was hot", "bus was late"]
    vecs = [[1.0, 0.0]] * len(texts)
    sel = NavTreeIndex(texts, vecs).retrieve([0.0, 0.0], "zebra", 5)
    assert 2 in sel


def test_invalid_inputs_are_refused():
    # Q: are bad inputs refused rather than silently used?
    texts, vecs = _data(5)
    with pytest.raises(ValueError):
        NavTreeIndex(texts, vecs[:4])
    idx = NavTreeIndex(texts, vecs)
    with pytest.raises(ValueError):
        idx.retrieve(vecs[0], "x", 10, alpha=1.5)
    with pytest.raises(ValueError):
        idx.retrieve(vecs[0], "x", -1)
