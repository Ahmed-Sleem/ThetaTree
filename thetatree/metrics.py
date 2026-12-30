"""Numeric metrics (CONTRACT_V3 §6). No plots: numbers only."""
import math

def recall_any_at_budget(selected_sets, evidence_sets):
    """Share of probes where at least one evidence item is in the selection."""
    if len(selected_sets) != len(evidence_sets):
        raise ValueError("one selection per probe is required")
    if not evidence_sets:
        raise ValueError("no probes")
    hits = sum(1 for s, e in zip(selected_sets, evidence_sets) if set(s) & set(e))
    return hits / len(evidence_sets)


def _average_ranks(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def spearman(x, y):
    """Spearman rank correlation with average ties. NaN if a side is constant."""
    if len(x) != len(y):
        raise ValueError("x and y must have the same length")
    if len(x) < 3:
        return float("nan")
    rx, ry = _average_ranks(list(x)), _average_ranks(list(y))
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    sxy = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    sxx = sum((a - mx) ** 2 for a in rx)
    syy = sum((b - my) ** 2 for b in ry)
    if sxx == 0 or syy == 0:
        return float("nan")
    return sxy / (sxx * syy) ** 0.5


def rank_average(values):
    """Ranks starting at 1; tied values share the average rank."""
    n = len(values)
    order = sorted(range(n), key=lambda i: values[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def pearson(x, y):
    n = len(x)
    if n < 2:
        return float("nan")
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    if sxx == 0.0 or syy == 0.0:
        return float("nan")
    return sxy / math.sqrt(sxx * syy)


def partial_spearman(x, y, z):
    """Spearman of x and y given z: residuals of the ranks of x and y after a linear
    fit on the ranks of z (one covariate), then Pearson of the residuals."""
    rx, ry, rz = rank_average(x), rank_average(y), rank_average(z)
    n = len(rz)
    mz = sum(rz) / n
    szz = sum((a - mz) ** 2 for a in rz)
    if szz == 0.0:
        return float("nan")

    def resid(r):
        mr = sum(r) / n
        slope = sum((a - mz) * (b - mr) for a, b in zip(rz, r)) / szz
        return [b - (mr + slope * (a - mz)) for a, b in zip(rz, r)]
    return pearson(resid(rx), resid(ry))
