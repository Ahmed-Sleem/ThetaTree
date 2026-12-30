"""Scoring and word-budget selection (CONTRACT_V3 §2.3, §5).

score = cos(query, message) + lam * radius. Messages are taken in score order
(ties: earlier message first) and added while the word budget allows. The
greedy rule stops at the first message that does not fit (documented; the
pilot used the same rule).
"""
import math


def cosine(a, b):
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return sum(x * y for x, y in zip(a, b)) / (na * nb)


def score_messages(query_vec, vectors, radii, lam):
    """Return a score per message: cosine + lam * radius."""
    if lam < 0:
        raise ValueError("lam must be >= 0")
    return [cosine(query_vec, v) + lam * r for v, r in zip(vectors, radii)]


def select_by_budget(scores, words, budget_words):
    """Indices of messages chosen under a word budget, best score first.

    scores: list of floats; words: list of int word counts (same length).
    Ties are broken by lower index (earlier message). Stops at the first
    message that does not fit in the remaining budget.
    """
    if len(scores) != len(words):
        raise ValueError("scores and words must have the same length")
    if budget_words < 0:
        raise ValueError("budget_words must be >= 0")
    order = sorted(range(len(scores)), key=lambda j: (-scores[j], j))
    chosen, used = [], 0
    for j in order:
        if used + words[j] > budget_words:
            break
        used += words[j]
        chosen.append(j)
    return chosen
