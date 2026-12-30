"""Length head: ridge regression from a message vector to its usefulness label
(CONTRACT_V3 §2.1, §13.2). Needs numpy (install the `experiments` extra).

- fit_ridge: closed-form ridge with an unpenalised intercept, optional sample weights.
- balance_weights: class-balanced weights by radius bin within each conversation
  (train only). Each message gets 1 / (size of its bin in its conversation),
  rescaled to mean 1.
- predict: raw score s = x . beta + intercept. The package turns s into a radius
  with the causal rule (radius.causal_radius).
"""
import numpy as np

BIN_EDGES = (0.0, 0.2, 0.4, 0.6, 0.8, 1.0000001)


def balance_weights(conv_ids, y):
    """Per-message weights: 1 / (count of the message's bin within its conversation)."""
    conv_ids = np.asarray(conv_ids)
    y = np.asarray(y, dtype=float)
    bins = np.digitize(y, BIN_EDGES[1:-1], right=False)
    w = np.zeros(len(y))
    for c in np.unique(conv_ids):
        m = conv_ids == c
        for b in np.unique(bins[m]):
            sel = m & (bins == b)
            w[sel] = 1.0 / sel.sum()
    return w * (len(w) / w.sum())


def fit_ridge(X, y, alpha, weights=None):
    """Weighted ridge with unpenalised intercept. Returns (beta, intercept)."""
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    if alpha < 0:
        raise ValueError("alpha must be >= 0")
    w = np.ones(len(y)) if weights is None else np.asarray(weights, dtype=float)
    if w.shape != y.shape or (w < 0).any():
        raise ValueError("weights must be non-negative and match y")
    sw = w.sum()
    mx = (w[:, None] * X).sum(axis=0) / sw
    my = float((w * y).sum() / sw)
    Xc = X - mx
    A = Xc.T @ (w[:, None] * Xc) + alpha * np.eye(X.shape[1])
    b = Xc.T @ (w * (y - my))
    beta = np.linalg.solve(A, b)
    intercept = my - float(mx @ beta)
    return beta, intercept


def predict(beta, intercept, X):
    return np.asarray(X, dtype=float) @ beta + intercept
