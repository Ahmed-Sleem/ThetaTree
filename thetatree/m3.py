"""M3, the ThetaTree method, and its controls (CONTRACT_V3 §2, §5, §13).

Per outer fold (grouped CV, §13.1):
1. Nested selection (§13.2): on the 8 training conversations, leave one pair out over
   the 4 inner pairs. For every (ridge alpha, balancing) pair, train the length head on
   the other inner pairs, then score each lambda by mean Recall@100 on the held-out inner
   pair. Pick the best by mean over the 4 inner pairs. Ties: first in the fixed order.
2. Refit the length head on all 8 training conversations with the chosen settings. Its
   raw score s is turned into a radius by the causal session-end rule (radius.py).
3. Score each held-out probe with cos(query, message) + lambda * radius and fill the
   word budget greedily (retrieve.select_by_budget). No label is used at inference.

Controls (T1 M4, T2): age (recency prior), message length, shuffled M3 radius. Each has
its own lambda chosen by the same inner procedure. Lambda 0 is the flat baseline M1.

Numpy is used for the head and for cosines (experiments extra).
"""
import math
import random

import numpy as np

from thetatree.radius import causal_radius, DEFAULT_M0, SD_FLOOR
from thetatree.retrieve import select_by_budget
from thetatree.length_head import fit_ridge, predict, balance_weights
from thetatree.metrics import spearman, partial_spearman
from thetatree.locomo import FOLDS

ALPHAS = [1.0, 10.0, 100.0, 1000.0]
BALANCES = [False, True]
LAMBDAS = [0.0, 0.05, 0.1, 0.2, 0.3, 0.5, 1.0]
SELECT_BUDGET = 100
CONTROLS = ["age", "length", "shuffled"]


def check_disjoint(train_sids, heldout_sids):
    """Refuse any training conversation that is also held out (leak guard, §4)."""
    overlap = set(train_sids) & set(heldout_sids)
    if overlap:
        raise ValueError(f"training pool overlaps held-out conversations: {sorted(overlap)}")


def _sigmoid(z):
    z = max(-50.0, min(50.0, z))
    return 1.0 / (1.0 + math.exp(-z))


def zsig(values):
    """Within-conversation z-score, then sigmoid: a radius-like value in (0, 1)."""
    v = np.asarray(values, dtype=float)
    mu = float(v.mean())
    sd = max(float(v.std()), SD_FLOOR)
    return [_sigmoid((x - mu) / sd) for x in v]


def train_head(ctx, train_sids, alpha, balance):
    """Ridge length head on the training conversations only (usefulness target A2)."""
    train_sids = list(train_sids)
    X = np.vstack([ctx["arr"][s]["V"] for s in train_sids])
    y = np.concatenate([ctx["arr"][s]["a2"] for s in train_sids])
    conv = np.concatenate([[i] * len(ctx["arr"][s]["a2"]) for i, s in enumerate(train_sids)])
    w = balance_weights(conv, y) if balance else None
    beta, intercept = fit_ridge(X, y, alpha, w)
    return beta, intercept


def radii_for(ctx, head, sids):
    """Causal radius per conversation: raw score from the head, then the session-end rule."""
    beta, intercept = head
    out = {}
    for s in sids:
        arr = ctx["arr"][s]
        raw = predict(beta, intercept, arr["V"]).tolist()
        out[s] = causal_radius(arr["sess"], raw, DEFAULT_M0)
    return out


def control_radii(ctx, sids, kind, m3_radii=None, seed=0):
    """Control radii for the given conversations."""
    out = {}
    for k, s in enumerate(sids):
        arr = ctx["arr"][s]
        if kind == "age":            # recency prior: newer messages (smaller age) score higher
            out[s] = zsig([-a for a in arr["age"]])
        elif kind == "length":       # longer messages score higher
            out[s] = zsig(arr["words"])
        elif kind == "shuffled":     # M3 radii permuted inside the conversation (fixed seed)
            r = list(m3_radii[s])
            random.Random(seed + k).shuffle(r)
            out[s] = r
        else:
            raise ValueError(kind)
    return out


def scored(ctx, probe_idx, radii, lam, budget):
    """Selected message positions for one probe (cos + lam * radius, greedy budget)."""
    p = ctx["probes"][probe_idx]
    arr = ctx["arr"][p["sample_id"]]
    cos = ctx["cos"][probe_idx]
    scores = [c + lam * r for c, r in zip(cos, radii[p["sample_id"]])]
    return select_by_budget(scores, arr["words"], budget)


def hits(ctx, probe_idx, sel):
    ev = ctx["probes"][probe_idx]["evidence_idx"]
    chosen = set(sel)
    h = [e in chosen for e in ev]
    return float(any(h)), float(all(h))


def recall_on(ctx, probe_idxs, radii, lam, budget):
    rows = []
    for pi in probe_idxs:
        rows.append(hits(ctx, pi, scored(ctx, pi, radii, lam, budget)))
    return rows


def probes_of(ctx, sids):
    S = set(sids)
    return [i for i, p in enumerate(ctx["probes"]) if p["sample_id"] in S]


def _mean_any(rows):
    return sum(r[0] for r in rows) / len(rows) if rows else float("nan")


def inner_pairs_for(train_pair_names):
    return [pair for name, pair in FOLDS if name in train_pair_names]


def select_m3(ctx, train_sids, inner_pairs):
    """Nested selection for M3. Returns (best_cfg, table). table rows are printed as numbers."""
    table = []
    for alpha in ALPHAS:
        for bal in BALANCES:
            per_lam = {lam: [] for lam in LAMBDAS}
            for pair in inner_pairs:
                inner_train = [s for s in train_sids if s not in pair]
                check_disjoint(inner_train, pair)
                head = train_head(ctx, inner_train, alpha, bal)
                radii = radii_for(ctx, head, pair)
                idxs = probes_of(ctx, pair)
                for lam in LAMBDAS:
                    per_lam[lam].append(_mean_any(recall_on(ctx, idxs, radii, lam, SELECT_BUDGET)))
            for lam in LAMBDAS:
                table.append({"alpha": alpha, "balance": bal, "lam": lam,
                              "inner_recall100": sum(per_lam[lam]) / len(per_lam[lam]),
                              "per_pair": per_lam[lam]})
    best = None
    for row in table:  # strict '>' keeps the first config in the fixed order on ties
        if best is None or row["inner_recall100"] > best["inner_recall100"]:
            best = row
    return best, table


def select_control(ctx, train_sids, inner_pairs, kind, m3_cfg):
    """Nested lambda selection for one control. Shuffled uses the chosen head."""
    table = []
    per_lam = {lam: [] for lam in LAMBDAS}
    for pair in inner_pairs:
        inner_train = [s for s in train_sids if s not in pair]
        idxs = probes_of(ctx, pair)
        if kind == "shuffled":
            head = train_head(ctx, inner_train, m3_cfg["alpha"], m3_cfg["balance"])
            base = radii_for(ctx, head, pair)
            radii = control_radii(ctx, pair, "shuffled", m3_radii=base)
        else:
            radii = control_radii(ctx, pair, kind)
        for lam in LAMBDAS:
            per_lam[lam].append(_mean_any(recall_on(ctx, idxs, radii, lam, SELECT_BUDGET)))
    for lam in LAMBDAS:
        table.append({"control": kind, "lam": lam, "inner_recall100": sum(per_lam[lam]) / len(per_lam[lam])})
    best = None
    for row in table:
        if best is None or row["inner_recall100"] > best["inner_recall100"]:
            best = row
    return best, table


def run_fold(ctx, fold_name, held_pair, fold_pairs):
    """One outer fold: nested selection, refit, held-out scoring. Returns plain numbers."""
    held = list(held_pair)
    train = [s for name, pair in FOLDS if name != fold_name for s in pair]
    check_disjoint(train, held)
    inner = inner_pairs_for([n for n, _ in FOLDS if n != fold_name])
    best, m3_table = select_m3(ctx, train, inner)
    head = train_head(ctx, train, best["alpha"], best["balance"])
    m3_radii = radii_for(ctx, head, held)
    ctrl_best, ctrl_tables = {}, {}
    for kind in CONTROLS:
        cb, ct = select_control(ctx, train, inner, kind, best)
        ctrl_best[kind], ctrl_tables[kind] = cb, ct
    # held-out radii per method
    radii_by = {"M3": m3_radii}
    for kind in CONTROLS:
        if kind == "shuffled":
            radii_by["shuffled"] = control_radii(ctx, held, "shuffled", m3_radii=m3_radii)
        else:
            radii_by[kind] = control_radii(ctx, held, kind)
    lam_by = {"M3": best["lam"]}
    lam_by.update({k: ctrl_best[k]["lam"] for k in CONTROLS})
    idxs = probes_of(ctx, held)
    probe_rows = {}
    for method in ["M3"] + CONTROLS:
        probe_rows[method] = {}
        for B in BUDGETS_MAIN:
            rows = recall_on(ctx, idxs, radii_by[method], lam_by[method], B)
            probe_rows[method][B] = [(pi, a, al) for pi, (a, al) in zip(idxs, rows)]
    messages = []
    for s in held:
        arr = ctx["arr"][s]
        for i in range(len(arr["a2"])):
            messages.append({"sid": s, "fold": fold_name, "dia_id": arr["ids"][i],
                             "radius": m3_radii[s][i], "a2": float(arr["a2"][i]),
                             "age": int(arr["age"][i]), "words": int(arr["words"][i]),
                             "shuffled": radii_by["shuffled"][s][i]})
    return {"fold": fold_name, "pair": held, "m3_choice": best, "m3_table": m3_table,
            "control_choice": ctrl_best, "control_tables": ctrl_tables,
            "probe_rows": probe_rows, "messages": messages,
            "inner_pairs": [list(p) for p in inner]}


BUDGETS_MAIN = [50, 100, 200, 400]
