"""Q: Do the recency and flat-similarity baselines pick what their names say, under the budget?"""
from thetatree.baselines import recency, flat_similarity


def test_recency_takes_newest_first():
    # Q: under a budget of two one-word messages, are the two newest chosen?
    assert sorted(recency([1, 1, 1, 1], 2)) == [2, 3]


def test_flat_similarity_takes_most_similar_first():
    # Q: is the most similar message chosen first?
    vecs = [[0.0, 1.0], [1.0, 0.0], [0.7, 0.7]]
    assert flat_similarity(vecs, [1, 1, 1], [1.0, 0.0], 1) == [1]


def test_budget_respected_by_baselines():
    # Q: do both baselines stay inside the word budget?
    words = [3, 5, 2, 7]
    assert sum(words[i] for i in recency(words, 9)) <= 9
    vecs = [[1, 0], [0, 1], [1, 1], [1, -1]]
    assert sum(words[i] for i in flat_similarity(vecs, words, [1, 0], 9)) <= 9
