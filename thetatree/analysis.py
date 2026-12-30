"""Pooled statistics, pass marks and reports for the grouped run (CONTRACT_V3 §6, §7, §13).

All intervals are percentile bootstraps with a fixed seed (1,000 resamples).
Recall intervals resample probes; correlation intervals resample messages.
Paired differences use the same resampled indices for both methods.
"""
import statistics

from thetatree.metrics import spearman, partial_spearman
from thetatree.locomo import FOLDS

N_BOOT = 1000
SEED = 0
BUDGETS = [50, 100, 200, 400]
RIVALS = ["M0_recency", "M1_flat", "M2_navtree"]
M3 = "M3_thetatree"
CONTROL_NAMES = {"age": "M4_age", "length": "M4_length", "shuffled": "M4_shuffled"}


def boot_indices(n, n_boot=None, seed=SEED):
    """Resampling indices, shape (n_boot, n). Fixed seed; the same rows serve every method."""
    import numpy as np
    n_boot = N_BOOT if n_boot is None else n_boot
    return np.random.default_rng(seed).integers(0, n, size=(n_boot, n))


def ci(stats):
    s = sorted(stats)
    return s[int(0.025 * len(s))], s[int(0.975 * len(s)) - 1]


def mean(xs):
    return sum(xs) / len(xs)


def recall_table(ctx, baseline_rows, fold_outputs):
    """{method: {B: [(any, all) per global probe]}} for every method."""
    n = len(ctx["probes"])
    out = {}
    for m in RIVALS:
        out[m] = {}
        for B in BUDGETS:
            rows = baseline_rows[(m, B)]
            out[m][B] = [(r["any"], r["all"]) for r in rows]
    for name in [M3] + [CONTROL_NAMES[k] for k in CONTROL_NAMES]:
        out[name] = {B: [None] * n for B in BUDGETS}
    for fo in fold_outputs:
        for key, method in [("M3", M3)] + [(k, CONTROL_NAMES[k]) for k in CONTROL_NAMES]:
            for B in BUDGETS:
                for pi, a, al in fo["probe_rows"][key][B]:
                    out[method][B][pi] = (a, al)
    for name in out:
        for B in BUDGETS:
            if any(v is None for v in out[name][B]):
                raise ValueError(f"missing probe results for {name} at B={B}")
    return out


def pooled_stats(ctx, table, boot):
    """Recall (any, all) pooled, with probe-level bootstrap CI, per method and budget."""
    res = {}
    for m, by_b in table.items():
        res[m] = {}
        for B in BUDGETS:
            anyv = [r[0] for r in by_b[B]]
            allv = [r[1] for r in by_b[B]]
            stats = [sum(anyv[i] for i in idx) / len(idx) for idx in boot]
            lo, hi = ci(stats)
            res[m][B] = {"any": mean(anyv), "lo": lo, "hi": hi, "all": mean(allv)}
    return res


def paired(table, a, b, B, boot):
    """Mean difference a - b (any) in points, with paired bootstrap CI."""
    x = [r[0] for r in table[a][B]]
    y = [r[0] for r in table[b][B]]
    d = [p - q for p, q in zip(x, y)]
    stats = [sum(d[i] for i in idx) / len(idx) for idx in boot]
    lo, hi = ci(stats)
    return {"diff": mean(d), "lo": lo, "hi": hi}


def fold_recall(ctx, table, method, B, fold_name):
    sub = [r[0] for i, r in enumerate(table[method][B]) if ctx["probes"][i]["fold"] == fold_name]
    return mean(sub) if sub else float("nan")


def best_rival(pooled, B):
    name = max(RIVALS, key=lambda m: pooled[m][B]["any"])
    return name, pooled[name][B]["any"]


def t1_t3(ctx, table, pooled, boot):
    """Rival test (§13.4) at B = 100: M3 minus the best of M0-M2, pooled and per fold."""
    rival, rival_val = best_rival(pooled, 100)
    diff = paired(table, M3, rival, 100, boot)
    folds = {}
    count = 0
    for name, _ in FOLDS:
        best_f = max(RIVALS, key=lambda m: fold_recall(ctx, table, m, 100, name))
        d = 100 * (fold_recall(ctx, table, M3, 100, name) - fold_recall(ctx, table, best_f, 100, name))
        folds[name] = {"best_rival": best_f, "diff_points": d, "meets_3": d >= 3.0}
        count += int(d >= 3.0)
    pooled_points = 100 * diff["diff"]
    return {"best_rival_pooled": rival, "diff_points": pooled_points,
            "ci_points": [100 * diff["lo"], 100 * diff["hi"]],
            "ci_above_zero": diff["lo"] > 0, "pooled_ge_3": pooled_points >= 3.0,
            "folds_meeting_3": count, "folds_ok": count >= 3,
            "per_fold": folds,
            "PASS": pooled_points >= 3.0 and diff["lo"] > 0 and count >= 3}


def budget_comparisons(table, pooled, boot):
    out = {}
    for B in BUDGETS:
        out[B] = {}
        for other in RIVALS + [CONTROL_NAMES[k] for k in CONTROL_NAMES]:
            d = paired(table, M3, other, B, boot)
            out[B][other] = {"diff_points": 100 * d["diff"], "ci_points": [100 * d["lo"], 100 * d["hi"]]}
    return out


def t2_radius(messages, boot_msg):
    """Correlation of radius with the usefulness label, pooled over held-out messages."""
    r = [m["radius"] for m in messages]
    y = [m["a2"] for m in messages]
    rec_age = [-m["age"] for m in messages]
    words = [m["words"] for m in messages]
    shuf = [m["shuffled"] for m in messages]

    def rho(x, z, idx=None):
        if idx is not None:
            x = [x[i] for i in idx]
            z = [z[i] for i in idx]
        return spearman(x, z)

    rho_m3 = rho(r, y)
    controls = {"age": rho(rec_age, y), "length": rho(words, y), "shuffled": rho(shuf, y)}
    best_name = max(controls, key=lambda k: controls[k])
    margin = rho_m3 - controls[best_name]
    boot_margin, boot_partial, boot_rho = [], [], []
    for idx in boot_msg:
        rr = rho(r, y, idx)
        boot_rho.append(rr)
        best_c = max(rho(rec_age, y, idx), rho(words, y, idx), rho(shuf, y, idx))
        boot_margin.append(rr - best_c)
        xr = [r[i] for i in idx]
        xy = [y[i] for i in idx]
        xw = [words[i] for i in idx]
        boot_partial.append(partial_spearman(xr, xy, xw))
    partial = partial_spearman(r, y, words)
    lo_r, hi_r = ci(boot_rho)
    lo_m, hi_m = ci(boot_margin)
    lo_p, hi_p = ci(boot_partial)
    return {"rho": rho_m3, "rho_ci": [lo_r, hi_r],
            "controls": controls, "best_control": best_name,
            "margin": margin, "margin_ci": [lo_m, hi_m],
            "margin_ge_0_05": margin >= 0.05,
            "partial_rho_given_log_words": partial, "partial_ci": [lo_p, hi_p],
            "partial_positive_ci_excludes_0": lo_p > 0,
            "PASS_T2": margin >= 0.05 and lo_p > 0}


def t2b_per_conversation(messages, conv_ids):
    per = {}
    for sid in conv_ids:
        sub = [m for m in messages if m["sid"] == sid]
        per[sid] = spearman([m["radius"] for m in sub], [m["a2"] for m in sub])
    vals = list(per.values())
    med = statistics.median(vals)
    return {"per_conversation": per, "median": med, "min": min(vals), "max": max(vals),
            "PASS_T2b": med > 0}


def g1_dev(fold_outputs):
    """Dev gate (G1): inner-pair mean Recall@100, M3 (chosen) vs M1 (lambda 0), per fold."""
    rows = []
    for fo in fold_outputs:
        ch = fo["m3_choice"]
        m1 = [r for r in fo["m3_table"] if r["lam"] == 0.0][0]
        rows.append({"fold": fo["fold"], "m3_inner": 100 * ch["inner_recall100"],
                     "m1_inner": 100 * m1["inner_recall100"],
                     "diff_points": 100 * (ch["inner_recall100"] - m1["inner_recall100"])})
    mean_diff = mean([r["diff_points"] for r in rows])
    return {"per_fold": rows, "mean_diff_points": mean_diff,
            "margin_points": 1.0, "note": "fixed margin of 1.0 point (seed stability removed, D35)",
            "PASS_G1": mean_diff > 1.0}
