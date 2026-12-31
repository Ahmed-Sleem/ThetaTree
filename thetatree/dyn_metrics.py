"""Metrics for the dynamic r scorer (vision v4, spec §7). Numpy only.

Every metric takes the pairs (i <= t) of one or more conversations, flattened.
Accuracy = share of right answers (exact after rounding, and within 1 point), always shown
next to the majority-bin baseline. AUC = ranking quality for 'high r' (r >= 7).
"""
import numpy as np

from thetatree.dyn_protocol import BIN_NAMES, HIGH_R, target_bin


def avg_rank(x):
    """Average ranks (ties share the mean rank), numpy."""
    x = np.asarray(x, dtype=float)
    order = np.argsort(x, kind="mergesort")
    xs = x[order]
    ranks = np.empty(len(x))
    _, start, counts = np.unique(xs, return_index=True, return_counts=True)
    avg = start + (counts + 1) / 2.0  # 1-based average rank of each tie group
    ranks[order] = np.repeat(avg, counts)
    return ranks


def spearman_np(x, y):
    """Spearman on arrays (NaN if either side is constant)."""
    rx, ry = avg_rank(x), avg_rank(y)
    if np.std(rx) == 0 or np.std(ry) == 0:
        return float("nan")
    return float(np.corrcoef(rx, ry)[0, 1])


def partial_spearman_np(x, y, z):
    """Spearman of x and y given z: residuals of the ranks after a linear fit on the rank of z."""
    rx, ry, rz = avg_rank(x), avg_rank(y), avg_rank(z)
    if np.std(rz) == 0:
        return float("nan")
    A = np.column_stack([np.ones_like(rz), rz])
    res = []
    for r in (rx, ry):
        beta, *_ = np.linalg.lstsq(A, r, rcond=None)
        res.append(r - A @ beta)
    if np.std(res[0]) == 0 or np.std(res[1]) == 0:
        return float("nan")
    return float(np.corrcoef(res[0], res[1])[0, 1])


def pearson_np(x, y):
    if np.std(x) == 0 or np.std(y) == 0:
        return float("nan")
    return float(np.corrcoef(x, y)[0, 1])


def flatten_pairs(preds_by_conv, targets_by_conv, words_by_conv=None):
    """Concatenate the lower-triangle pairs of several conversations.
    preds_by_conv / targets_by_conv: dicts sample -> (n, n) arrays (NaN above the diagonal).
    Returns (pred, target, log_len) 1-d arrays."""
    from thetatree.dyn_protocol import log_length, lower_mask
    P, Y, L = [], [], []
    for s in preds_by_conv:
        p = preds_by_conv[s]
        y = targets_by_conv[s]
        m = lower_mask(y.shape[0])
        P.append(p[m])
        Y.append(y[m])
        if words_by_conv is not None:
            ll = log_length(words_by_conv[s])
            L.append(np.broadcast_to(ll[None, :], y.shape)[m])
    pred = np.concatenate(P)
    target = np.concatenate(Y)
    loglen = np.concatenate(L) if L else None
    return pred, target, loglen


def auc(y_bool, score):
    y = np.asarray(y_bool).astype(bool)
    s = np.asarray(score, dtype=float)
    pos, neg = s[y], s[~y]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    order = np.argsort(np.concatenate([pos, neg]), kind="mergesort")
    ranks = np.empty(len(order))
    allv = np.concatenate([pos, neg])
    ranks[order] = np.arange(1, len(order) + 1)
    # average ranks for ties
    _, inv, counts = np.unique(allv, return_inverse=True, return_counts=True)
    sums = np.bincount(inv, weights=ranks)
    avg = (sums / counts)[inv]
    r_pos = avg[: len(pos)].sum()
    return float((r_pos - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def average_precision(y_bool, score):
    y = np.asarray(y_bool).astype(int)
    s = np.asarray(score, dtype=float)
    if y.sum() == 0:
        return float("nan")
    order = np.argsort(-s, kind="mergesort")
    yy = y[order]
    hits = np.cumsum(yy)
    prec = hits / np.arange(1, len(yy) + 1)
    return float((prec * yy).sum() / yy.sum())


def summarise(pred, target, loglen=None):
    """All metrics on flattened pairs. Returns a dict (floats)."""
    pred = np.asarray(pred, dtype=float)
    target = np.asarray(target, dtype=float)
    out = {}
    out["n_pairs"] = int(len(target))
    out["spearman"] = spearman_np(pred, target)
    out["pearson"] = pearson_np(pred, target)
    out["mae"] = float(np.mean(np.abs(pred - target)))
    out["rmse"] = float(np.sqrt(np.mean((pred - target) ** 2)))
    rounded = np.clip(np.rint(pred), 0, 10)
    out["accuracy_exact"] = float(np.mean(rounded == target))
    out["accuracy_within1"] = float(np.mean(np.abs(rounded - target) <= 1))
    tb = target_bin(target)
    counts = np.bincount(tb, minlength=4)
    out["majority_bin_accuracy"] = float(counts.max() / counts.sum())
    pb = target_bin(rounded)
    recalls, bias = [], {}
    for b, name in enumerate(BIN_NAMES):
        m = tb == b
        if m.sum() == 0:
            bias[name] = float("nan")
            continue
        recalls.append(float(np.mean(pb[m] == b)))
        bias[name] = float(np.mean(pred[m]) - np.mean(target[m]))
    out["balanced_accuracy_bins"] = float(np.mean(recalls)) if recalls else float("nan")
    out["bias_by_bin"] = bias
    out["bias_max_abs"] = float(np.nanmax([abs(v) for v in bias.values()]))
    out["balanced_accuracy_by_bin"] = {}
    for b, name in enumerate(BIN_NAMES):
        m = tb == b
        out["balanced_accuracy_by_bin"][name] = float(np.mean(pb[m] == b)) if m.sum() else float("nan")
    high = target >= HIGH_R
    out["auc_high_r"] = auc(high, pred)
    out["ap_high_r"] = average_precision(high, pred)
    out["ap_high_r_chance"] = float(np.mean(high))
    if loglen is not None:
        out["partial_spearman_given_length"] = partial_spearman_np(pred, target, loglen)
        out["spearman_length_vs_target"] = spearman_np(loglen, target)
    return out
