"""NavTree rival M2 (CONTRACT_V3 §5, §13.6), re-implemented from arXiv:2610.06902.

Written from the paper's method section (Sec. 3, Algorithm 1). No code copied;
the paper's ancillary code was not used. Zero LLM calls.

Structure
- Leaves = messages in session order. Balanced binary segment tree over leaves.
- Internal node: its descendant text concatenated (extractive, no LLM) and the
  normalised mean of its descendant leaf vectors (deterministic).
- Anchors: top-K leaves by the fused leaf score (dense cosine + BM25).
- Steiner-active mask: union of root-to-anchor paths.
- Hybrid frontier walk from the root: score = (1-alpha)*cos~ + alpha*bm25~, both
  min-max normalised over the current frontier. Internal nodes are split into
  their active children; only leaves are emitted.
- Flat tail-fill: unselected leaves ranked by the fused score (percentile ranks
  over all leaves), added while they fit. A leaf that does not fit is skipped and
  the fill continues (as in the paper's Algorithm 1, lines 17-22).

Documented choices where the paper leaves room (see research/DECISIONS.md D53):
- BM25 span score: standard BM25 (k1=1.5, b=0.75) of the query against the
  span's concatenated text, with IDF and average length taken from the leaves.
- Internal dense vector = normalised mean of descendant leaf vectors.
- Percentile rank = share of leaves with a score <= this leaf's score.
- Fixed K_leaves (no auto-scaling at tight budgets).
"""
import math
import re

DEFAULT_K_LEAVES = 10
DEFAULT_ALPHA = 0.35
BM25_K1 = 1.5
BM25_B = 0.75
_EPS = 1e-9
_TOKEN = re.compile(r"\w+")


def _unit(v):
    n = math.sqrt(sum(x * x for x in v))
    if n == 0.0:
        return [0.0] * len(v)
    return [x / n for x in v]


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _minmax(values):
    lo, hi = min(values), max(values)
    rng = hi - lo
    return [(v - lo) / (rng + _EPS) for v in values]


def _percentile(values):
    """Share of values <= each value (percentile rank in (0, 1])."""
    n = len(values)
    srt = sorted(values)
    out = []
    for v in values:
        lo, hi = 0, n
        while lo < hi:  # bisect_right
            mid = (lo + hi) // 2
            if srt[mid] <= v:
                lo = mid + 1
            else:
                hi = mid
        out.append(lo / n)
    return out


class NavTreeIndex:
    """Index over one conversation's messages (in session order)."""

    def __init__(self, texts, vectors):
        if len(texts) != len(vectors):
            raise ValueError("texts and vectors must have the same length")
        if not texts:
            raise ValueError("need at least one message")
        self.n = len(texts)
        self.texts = list(texts)
        self.words = [len(t.split()) for t in texts]
        self.leaf_vec = [_unit([float(x) for x in v]) for v in vectors]
        self.leaf_tok = [_TOKEN.findall(t.lower()) for t in texts]
        self.leaf_tf = [self._counts(toks) for toks in self.leaf_tok]
        self.leaf_len = [len(toks) for toks in self.leaf_tok]
        self.avgdl = max(sum(self.leaf_len) / self.n, 1.0)
        df = {}
        for tf in self.leaf_tf:
            for term in tf:
                df[term] = df.get(term, 0) + 1
        self.idf = {t: math.log(1 + (self.n - c + 0.5) / (c + 0.5)) for t, c in df.items()}
        self._build()

    @staticmethod
    def _counts(tokens):
        out = {}
        for t in tokens:
            out[t] = out.get(t, 0) + 1
        return out

    def _build(self):
        # Nodes: index 0 is the root. Arrays are filled by a deterministic split.
        self.lo, self.hi, self.left, self.right, self.parent = [], [], [], [], []
        self.is_leaf, self.leaf_of = [], []
        self.node_vec, self.node_tf, self.node_len = [], [], []
        self.leaf_node = [None] * self.n
        self._make(0, self.n, None)

    def _make(self, lo, hi, parent):
        idx = len(self.lo)
        self.lo.append(lo)
        self.hi.append(hi)
        self.left.append(None)
        self.right.append(None)
        self.parent.append(parent)
        self.is_leaf.append(hi - lo == 1)
        self.leaf_of.append(lo if hi - lo == 1 else None)
        if hi - lo == 1:
            self.leaf_node[lo] = idx
            self.node_vec.append(self.leaf_vec[lo])
            self.node_tf.append(self.leaf_tf[lo])
            self.node_len.append(self.leaf_len[lo])
            return idx
        mid = (lo + hi) // 2
        self.left[idx] = self._make(lo, mid, idx)
        self.right[idx] = self._make(mid, hi, idx)
        span = range(lo, hi)
        dim = len(self.leaf_vec[0])
        mean = [0.0] * dim
        for i in span:
            for d, x in enumerate(self.leaf_vec[i]):
                mean[d] += x
        self.node_vec.append(_unit(mean))
        tf = {}
        for i in span:
            for t, c in self.leaf_tf[i].items():
                tf[t] = tf.get(t, 0) + c
        self.node_tf.append(tf)
        self.node_len.append(sum(self.leaf_len[i] for i in span))
        return idx

    @property
    def num_nodes(self):
        return len(self.lo)

    def depth(self):
        d = 0
        for i in range(self.n):
            k, steps = self.leaf_node[i], 0
            while self.parent[k] is not None:
                k = self.parent[k]
                steps += 1
            d = max(d, steps)
        return d

    def _bm25(self, q_terms, tf, length):
        s = 0.0
        norm = BM25_K1 * (1 - BM25_B + BM25_B * length / self.avgdl)
        for t in q_terms:
            f = tf.get(t, 0)
            if f:
                s += self.idf.get(t, 0.0) * f * (BM25_K1 + 1) / (f + norm)
        return s

    def retrieve(self, query_vec, query_text, budget_words,
                 k_leaves=DEFAULT_K_LEAVES, alpha=DEFAULT_ALPHA):
        """Return leaf indices (message positions) chosen under the word budget."""
        if budget_words < 0:
            raise ValueError("budget_words must be >= 0")
        if not (0.0 <= alpha <= 1.0):
            raise ValueError("alpha must be in [0, 1]")
        if k_leaves < 1:
            raise ValueError("k_leaves must be >= 1")
        q = _unit([float(x) for x in query_vec])
        q_terms = _TOKEN.findall(query_text.lower())

        # Leaf-level fused score (anchors and tail-fill), percentile ranks.
        leaf_cos = [_dot(q, v) for v in self.leaf_vec]
        leaf_bm = [self._bm25(q_terms, self.leaf_tf[i], self.leaf_len[i]) for i in range(self.n)]
        pc, pb = _percentile(leaf_cos), _percentile(leaf_bm)
        fused = [(1 - alpha) * c + alpha * b for c, b in zip(pc, pb)]

        # Anchors and Steiner-active mask (union of root-to-anchor paths).
        k = min(k_leaves, self.n)
        anchors = sorted(range(self.n), key=lambda i: (-fused[i], i))[:k]
        active = set()
        for a in anchors:
            node = self.leaf_node[a]
            while node is not None:
                if node in active:
                    break
                active.add(node)
                node = self.parent[node]

        # Hybrid frontier walk: emit leaves only.
        selected, used = [], 0
        frontier = [0]
        while frontier and used < budget_words:
            cos_f = [_dot(q, self.node_vec[v]) for v in frontier]
            bm_f = [self._bm25(q_terms, self.node_tf[v], self.node_len[v]) for v in frontier]
            cn, bn = _minmax(cos_f), _minmax(bm_f)
            scores = [(1 - alpha) * c + alpha * b for c, b in zip(cn, bn)]
            best_pos = min(range(len(frontier)), key=lambda j: (-scores[j], frontier[j]))
            v = frontier.pop(best_pos)
            if self.is_leaf[v]:
                leaf = self.leaf_of[v]
                if used + self.words[leaf] <= budget_words:
                    selected.append(leaf)
                    used += self.words[leaf]
            else:
                for c in (self.left[v], self.right[v]):
                    if c in active:
                        frontier.append(c)

        # Flat tail-fill over unselected leaves, by fused score (global).
        chosen = set(selected)
        order = sorted((i for i in range(self.n) if i not in chosen), key=lambda i: (-fused[i], i))
        for i in order:
            if used >= budget_words:
                break
            if used + self.words[i] <= budget_words:
                selected.append(i)
                used += self.words[i]
        return selected


def navtree_retrieve(texts, vectors, query_vec, query_text, budget_words,
                     k_leaves=DEFAULT_K_LEAVES, alpha=DEFAULT_ALPHA):
    """One-shot helper: build the tree and retrieve. Returns leaf indices."""
    return NavTreeIndex(texts, vectors).retrieve(query_vec, query_text, budget_words,
                                                 k_leaves=k_leaves, alpha=alpha)
