"""ThetaTree: conversation-relative radius memory for agents (core method).

Each message has a direction (its embedding, unit length) and a radius in [0, 1]
(how useful it is expected to be later, relative to its own conversation).
Retrieval scores a message as cosine(query, message) + lam * radius and fills a
word budget greedily. The radius of a message is computed when it is written,
from earlier messages only, and is never changed afterwards.
"""
from thetatree.radius import causal_radius, NEUTRAL_RADIUS, DEFAULT_M0
from thetatree.memory import ThetaTreeMemory
from thetatree.retrieve import select_by_budget
from thetatree.metrics import recall_any_at_budget, spearman

__version__ = "0.1.0"
__all__ = [
    "ThetaTreeMemory", "causal_radius", "select_by_budget",
    "recall_any_at_budget", "spearman", "NEUTRAL_RADIUS", "DEFAULT_M0",
]
