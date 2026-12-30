"""ThetaTreeMemory: the main method as one object (CONTRACT_V3 §2, §5).

Usage:
    mem = ThetaTreeMemory()
    mem.add("D1:1", session=1, text="...", raw=0.3, vector=[...])
    ids = mem.retrieve(query_vector, budget_words=100, lam=0.2)

Messages must be added in chronological order. A message's radius is computed
at add() time from earlier messages only and stored; later messages never change it.
The raw score comes from the caller's length head; the vector from the caller's embedder.
"""
from thetatree.radius import radius_from_history, DEFAULT_M0
from thetatree.retrieve import score_messages, select_by_budget


class ThetaTreeMemory:
    def __init__(self, m0=DEFAULT_M0):
        self.m0 = m0
        self.ids, self.sessions, self.raws = [], [], []
        self.vectors, self.words, self.radii = [], [], []

    def __len__(self):
        return len(self.ids)

    def _allowed_history(self, session):
        if session == 1:
            return [r for r, s in zip(self.raws, self.sessions) if s == 1]
        return [r for r, s in zip(self.raws, self.sessions) if s < session]

    def add(self, msg_id, session, text, raw, vector):
        if self.sessions and session < self.sessions[-1]:
            raise ValueError("messages must be added in session order")
        if msg_id in self.ids:
            raise ValueError(f"duplicate id {msg_id!r}")
        if self.vectors and len(vector) != len(self.vectors[0]):
            raise ValueError("all vectors must have the same dimension")
        radius = radius_from_history(raw, self._allowed_history(session), self.m0)
        self.ids.append(msg_id)
        self.sessions.append(session)
        self.raws.append(float(raw))
        self.vectors.append([float(x) for x in vector])
        self.words.append(len(text.split()))
        self.radii.append(radius)
        return radius

    def retrieve(self, query_vector, budget_words, lam=0.0):
        scores = score_messages(query_vector, self.vectors, self.radii, lam)
        chosen = select_by_budget(scores, self.words, budget_words)
        return [self.ids[j] for j in chosen]
