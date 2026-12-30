"""Architecture bake-off runner (research/ARCH_BAKEOFF_CONTRACT.md §4-5).

Per outer fold and candidate:
1. Inner selection: leave-one-pair-out over the 4 inner pairs of the training pool. Choice criterion:
   mean Spearman(r, A2) on the held-out inner pair. The outer held-out pair is never used.
2. Refit on all 8 training conversations with the chosen config, once per seed.
3. Score the held-out pair (rho, Recall@100 at fixed lambda) and the training pool (for the gap).
"""
import math

from thetatree import archs, m3
from thetatree.metrics import spearman
from thetatree.locomo import FOLDS

RECALL_LAMBDA = 0.3   # same for all candidates, so the comparison isolates the scorer
RECALL_BUDGET = 100


def _mean(xs):
    xs = [x for x in xs if x == x]
    return sum(xs) / len(xs) if xs else float("nan")


def rho_radii(ctx, sids, radii_by_sid):
    x, y = [], []
    for s in sids:
        x.extend(radii_by_sid[s])
        y.extend(ctx["arr"][s]["a2"].tolist())
    return spearman(x, y)


def _safe(v):
    return -math.inf if (v is None or v != v) else v


def inner_select(ctx, train_sids, inner_pairs, arch, grid, seed=0):
    table = []
    for cfg in grid:
        per_pair = []
        for pair in inner_pairs:
            inner_train = [s for s in train_sids if s not in pair]
            out = archs.fit_predict(arch, cfg, ctx, inner_train, list(pair), seed)
            per_pair.append(rho_radii(ctx, list(pair), archs.radii_from_raw(ctx, out["eval"])))
        table.append({"cfg": cfg, "inner_rho": _mean(per_pair), "per_pair": per_pair})
    best = None
    for row in table:   # strict '>' keeps the first config in grid order on ties
        if best is None or _safe(row["inner_rho"]) > _safe(best["inner_rho"]):
            best = row
    return best, table


def run_fold(ctx, fold_name, held_pair, arch, seeds, grid):
    held = list(held_pair)
    train = [s for name, pair in FOLDS if name != fold_name for s in pair]
    m3.check_disjoint(train, held)
    inner = m3.inner_pairs_for([n for n, _ in FOLDS if n != fold_name])
    best, table = inner_select(ctx, train, inner, arch, grid)
    per_seed = []
    for seed in seeds:
        out = archs.fit_predict(arch, best["cfg"], ctx, train, held, seed)
        rad_h = archs.radii_from_raw(ctx, out["eval"])
        rad_t = archs.radii_from_raw(ctx, out["train"])
        rec_rows = m3.recall_on(ctx, m3.probes_of(ctx, held), rad_h, RECALL_LAMBDA, RECALL_BUDGET)
        per_conv = {s: spearman(rad_h[s], ctx["arr"][s]["a2"].tolist()) for s in held}
        rho_h = rho_radii(ctx, held, rad_h)
        rho_t = rho_radii(ctx, train, rad_t)
        per_seed.append({
            "seed": seed,
            "rho_heldout": rho_h,
            "rho_train": rho_t,
            "gap": rho_t - rho_h,
            "recall100": _mean([r[0] for r in rec_rows]),
            "per_conv_rho": per_conv,
            "radii": {s: [round(x, 6) for x in rad_h[s]] for s in held},
        })
    len_radii = m3.control_radii(ctx, held, "length")
    return {
        "fold": fold_name,
        "pair": held,
        "arch": arch,
        "choice": {"cfg": best["cfg"], "inner_rho": best["inner_rho"]},
        "inner_table": table,
        "n_probes": len(m3.probes_of(ctx, held)),
        "n_messages": sum(len(ctx["arr"][s]["a2"]) for s in held),
        "rho_length_heldout": rho_radii(ctx, held, len_radii),
        "length_radii": {s: [round(x, 6) for x in len_radii[s]] for s in held},
        "per_seed": per_seed,
    }


def pooled(ctx, fold_results, seed_list):
    """Pool the held-out messages of all folds (fixed order) for one candidate. Returns per-seed numbers."""
    rows = []
    for seed in seed_list:
        xs, ys = [], []
        for fr in fold_results:
            ps = next(p for p in fr["per_seed"] if p["seed"] == seed)
            for s in fr["pair"]:
                xs.extend(ps["radii"][s])
                ys.extend(ctx["arr"][s]["a2"].tolist())
        rows.append({"seed": seed, "rho": spearman(xs, ys)})
    return rows


def summarise(ctx, results_by_arch, folds_order):
    """results_by_arch: {arch: [fold_result, ...]} with fold results in folds_order."""
    out = {}
    ridge = results_by_arch.get("ridge")
    ridge_fold_rho = None
    if ridge:
        ridge_fold_rho = [_mean([p["rho_heldout"] for p in fr["per_seed"]]) for fr in ridge]
    for arch, frs in results_by_arch.items():
        seeds = sorted({p["seed"] for fr in frs for p in fr["per_seed"]})
        pool = pooled(ctx, frs, seeds)
        rho_vals = [r["rho"] for r in pool]
        # length control, pooled over the same folds (length radii are deterministic)
        xs, ys = [], []
        for fr in frs:
            for s in fr["pair"]:
                xs.extend(fr["length_radii"][s])
                ys.extend(ctx["arr"][s]["a2"].tolist())
        rho_len = spearman(xs, ys)
        fold_rho = [_mean([p["rho_heldout"] for p in fr["per_seed"]]) for fr in frs]
        gaps = [_mean([p["gap"] for p in fr["per_seed"]]) for fr in frs]
        rec_pool = []
        for seed in seeds:
            tot = sum(p["recall100"] * fr["n_probes"] for fr in frs for p in fr["per_seed"] if p["seed"] == seed)
            n = sum(fr["n_probes"] for fr in frs)
            rec_pool.append(tot / n)
        per_conv_med = []
        for seed in seeds:
            vals = [v for fr in frs for p in fr["per_seed"] if p["seed"] == seed for v in p["per_conv_rho"].values()]
            vals.sort()
            per_conv_med.append(vals[len(vals) // 2] if vals else float("nan"))
        mean_rho = _mean(rho_vals)
        sd_rho = (sum((v - mean_rho) ** 2 for v in rho_vals) / max(1, len(rho_vals) - 1)) ** 0.5 if len(rho_vals) > 1 else 0.0
        entry = {
            "seeds": seeds,
            "rho_per_seed": rho_vals,
            "rho_mean": mean_rho,
            "rho_sd": sd_rho,
            "rho_length": rho_len,
            "margin_over_length": mean_rho - rho_len,
            "fold_rho": fold_rho,
            "fold_gap": gaps,
            "gap_mean": _mean(gaps),
            "recall100_per_seed": rec_pool,
            "recall100_mean": _mean(rec_pool),
            "per_conv_median_per_seed": per_conv_med,
            "chosen_cfg_per_fold": [fr["choice"]["cfg"] for fr in frs],
        }
        if ridge_fold_rho is not None and arch != "ridge" and len(frs) == len(ridge):
            wins = sum(1 for a, b in zip(fold_rho, ridge_fold_rho) if a >= b)
            entry["folds_at_least_ridge"] = wins
        out[arch] = entry
    if "ridge" in out:
        rmean = out["ridge"]["rho_mean"]
        for arch, e in out.items():
            if arch == "ridge":
                e["verdict"] = "BASELINE"
                continue
            diff = e["rho_mean"] - rmean
            e["diff_vs_ridge"] = diff
            ok = diff >= 0.02 and e.get("folds_at_least_ridge", 0) >= 3 and e["gap_mean"] <= 0.10
            e["verdict"] = "BEATS_RIDGE" if ok else "NO"
    return out
