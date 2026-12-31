"""Baselines M0 (recency) and M1 (flat similarity) at the same word budget (CONTRACT_V3 §5).

Both return message indices in selection order, using the same greedy word
budget as ThetaTree (select_by_budget).
"""
from thetatree.retrieve import cosine, select_by_budget


def recency(words, budget_words):
    """Newest messages first (later index = newer)."""
    scores = [float(i) for i in range(len(words))]
    return select_by_budget(scores, words, budget_words)


def flat_similarity(vectors, words, query_vec, budget_words):
    """Cosine to the query, best first, under the word budget."""
    scores = [cosine(query_vec, v) for v in vectors]
    return select_by_budget(scores, words, budget_words)
