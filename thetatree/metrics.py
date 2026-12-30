"""Numeric metrics (CONTRACT_V3 §6). No plots: numbers only."""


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
