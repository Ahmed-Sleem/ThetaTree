"""The prefix protocol, the target bins, and the controls (vision v4, spec §4, §6, §8).

Prefix protocol: at step t the model has seen messages 0..t only. It outputs r_hat(i, t) for
every i <= t. The target is the carry-forward label r(i, t). Conversations are independent.
Helpers here work on full (n, n) matrices where entry [t, i] is only used when i <= t.
"""
import numpy as np

BIN_EDGES = [3, 6, 8]  # bins: 0-3, 4-6, 7-8, 9-10
BIN_NAMES = ["0-3", "4-6", "7-8", "9-10"]
HIGH_R = 7  # "high r" = r >= 7 (AUC and AP are reported for it)


def lower_mask(n):
    """Boolean (n, n) mask of the pairs i <= t (row t, column i)."""
    return np.tril(np.ones((n, n), dtype=bool))


def target_bin(values):
    v = np.asarray(values, dtype=float)
    return np.digitize(v, [e + 0.5 for e in BIN_EDGES])  # 0..3


def recency_control(n):
    """r_rec(i, t) = 10 * (i + 1) / (t + 1): newer messages score higher (spec §8)."""
    t = np.arange(n)[:, None].astype(float)
    i = np.arange(n)[None, :].astype(float)
    return 10.0 * (i + 1) / (t + 1)


def length_control(words):
    """r_len(i, t) = 10 * percentile rank of message i's length among messages 0..t (ties count half).
    Log length is monotone in words, so ranks are the same as for log(1 + words).
    Row t uses messages 0..t only. Spec §8."""
    w = np.asarray(words, dtype=float)
    n = len(w)
    out = np.full((n, n), np.nan)
    for t in range(n):
        seen = w[: t + 1]
        for i in range(t + 1):
            less = np.sum(seen < w[i])
            equal = np.sum(seen == w[i]) - 1  # exclude itself
            out[t, i] = 10.0 * (less + 0.5 * equal) / max(t, 1)
    return out


def log_length(words):
    """Length input: log(1 + words) / 5 (same scaling as the earlier scorer)."""
    return np.log1p(np.asarray(words, dtype=float)) / 5.0


AGE_EDGES = [1, 2, 3, 5, 9, 17, 33, 65, 129, 257]  # bucket k holds ages in [edge_{k-1}, edge_k)
N_AGE_BUCKETS = len(AGE_EDGES) + 1                  # 11 buckets: 0, 1, 2, 3-4, 5-8, ... 257+


def age_bucket(age):
    """Bucket index of the age t - i (spec §5: 'age bucket'). Integers >= 0."""
    return np.searchsorted(np.asarray(AGE_EDGES), np.asarray(age), side="right")


def age_matrix(n):
    """Age bucket of (i, t): bucket(t - i) for i <= t, 0 above the diagonal. Long ints. Causal."""
    t = np.arange(n)[:, None]
    i = np.arange(n)[None, :]
    return np.where(i <= t, age_bucket(np.maximum(t - i, 0)), 0).astype(np.int64)


def constant_control(train_targets, n):
    """Predict the training mean everywhere (the floor)."""
    return np.full((n, n), float(np.mean(train_targets)))
