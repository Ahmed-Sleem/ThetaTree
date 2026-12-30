"""Baseline evaluation on the grouped folds (CONTRACT_V3 §4, §5, §6, §13).

Pool = the whole conversation (§5). Budgets in words (D28). Recall@B: share of
answerable probes with at least one evidence message in the selection
(recall_any); recall_all = every evidence message inside the budget. Adversarial
and no-evidence probes are excluded and counted. Uncertainty: percentile
bootstrap over probes, 1,000 resamples, fixed seed.

Only M0 (recency), M1 (flat similarity) and M2 (NavTree) run here. None has
fitted parameters, so the five grouped folds are reported without any selection step.
"""
import random
from thetatree.baselines import recency, flat_similarity
from thetatree.locomo import FOLDS, align_messages, answerable_probes, load_tables, load_locomo_text
from thetatree.navtree import NavTreeIndex

BUDGETS = [50, 100, 200, 400]
BOOT_N = 1000
BOOT_SEED = 0


def build_context(locomo_json, dataset_dir, embed):
    """Return per-conversation texts, vectors, questions, and the probe list."""
    text = load_locomo_text(locomo_json)
    msg_rows, probe_rows, _ = load_tables(dataset_dir)
    texts = align_messages(text, msg_rows)
    vecs = {sid: embed(t) for sid, t in texts.items()}
    probes = answerable_probes(probe_rows)
    for p in probes:
        p["question"] = text[p["sample_id"]]["qa"][p["question_index"]]["question"]
    qvecs = embed([p["question"] for p in probes])
    for p, qv in zip(probes, qvecs):
        p["qvec"] = qv
    fold_of = {c: name for name, pair in FOLDS for c in pair}
    for p in probes:
        p["fold"] = fold_of[p["sample_id"]]
    dia = {sid: {m["dia_id"]: i for i, m in enumerate(text[sid]["messages"])} for sid in text}
    for p in probes:
        p["evidence_idx"] = sorted(dia[p["sample_id"]][e] for e in p["evidence"])
    arr = build_arrays(msg_rows, texts, vecs)
    return {"texts": texts, "vecs": vecs, "probes": probes, "embedder": getattr(embed, "name", "?"),
            "arr": arr}


def build_arrays(msg_rows, texts, vecs):
    """Per-conversation arrays for M3: unit vectors, session, usefulness label A2_norm,
    age, word counts and dia_ids, all in msg_index order."""
    import numpy as np
    by = {}
    for r in msg_rows:
        by.setdefault(r["sample_id"], []).append(r)
    out = {}
    for sid, rows in by.items():
        rows.sort(key=lambda r: int(r["msg_index"]))
        V = np.asarray(vecs[sid], dtype=float)
        V = V / np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-12)
        out[sid] = {
            "V": V,
            "sess": [int(r["session"]) for r in rows],
            "a2": np.asarray([float(r["A2_norm"]) for r in rows]),
            "age": [int(r["age"]) for r in rows],
            "words": [len(t.split()) for t in texts[sid]],
            "ids": [r["dia_id"] for r in rows],
        }
    return out


def select(method, ctx, p, budget, cache):
    sid = p["sample_id"]
    texts, vecs = ctx["texts"][sid], ctx["vecs"][sid]
    words = [len(t.split()) for t in texts]
    if method == "M0_recency":
        return recency(words, budget)
    if method == "M1_flat":
        return flat_similarity(vecs, words, p["qvec"], budget)
    if method == "M2_navtree":
        if sid not in cache:
            cache[sid] = NavTreeIndex(texts, vecs)
        return cache[sid].retrieve(p["qvec"], p["question"], budget)
    raise ValueError(f"unknown method {method}")


def run_method(method, ctx, budget):
    """Per-probe (recall_any, recall_all) for one method and budget, in probe order."""
    cache, rows = {}, []
    for p in ctx["probes"]:
        sel = select(method, ctx, p, budget, cache)
        chosen = set(sel)
        ev = p["evidence_idx"]
        hits = [e in chosen for e in ev]
        rows.append({"any": float(any(hits)), "all": float(all(hits)),
                     "fold": p["fold"], "sample_id": p["sample_id"]})
    return rows


def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")


def bootstrap_ci(values, n=BOOT_N, seed=BOOT_SEED):
    rng = random.Random(seed)
    m = len(values)
    stats = sorted(sum(values[rng.randrange(m)] for _ in range(m)) / m for _ in range(n))
    return stats[int(0.025 * n)], stats[int(0.975 * n) - 1]


def paired_ci(a, b, n=BOOT_N, seed=BOOT_SEED):
    """CI of mean(a - b) over probes, paired resampling (same probes in both)."""
    rng = random.Random(seed)
    d = [x - y for x, y in zip(a, b)]
    m = len(d)
    stats = sorted(sum(d[rng.randrange(m)] for _ in range(m)) / m for _ in range(n))
    return mean(d), stats[int(0.025 * n)], stats[int(0.975 * n) - 1]


METHODS = ["M0_recency", "M1_flat", "M2_navtree"]


def run_all(ctx, budgets=BUDGETS, methods=METHODS):
    """Return {(method, budget): rows}. Rows keep probe order, so paired tests line up."""
    return {(m, b): run_method(m, ctx, b) for m in methods for b in budgets}


def summarise(results, budgets=BUDGETS, methods=METHODS):
    lines = []
    lines.append("| Method | Budget | Recall@B (any) | 95% CI | Recall-all | Probes |")
    lines.append("|---|---|---|---|---|---|")
    table = {}
    for m in methods:
        for b in budgets:
            rows = results[(m, b)]
            anyv = [r["any"] for r in rows]
            lo, hi = bootstrap_ci(anyv)
            table[(m, b)] = mean(anyv)
            lines.append(f"| {m} | {b} | {100*mean(anyv):.1f} | [{100*lo:.1f}, {100*hi:.1f}] | "
                         f"{100*mean([r['all'] for r in rows]):.1f} | {len(rows)} |")
    return "\n".join(lines), table


def per_fold(results, budgets=BUDGETS, methods=METHODS):
    lines = ["| Method | Budget | " + " | ".join(name for name, _ in FOLDS) + " |",
             "|---|---|" + "---|" * len(FOLDS)]
    for m in methods:
        for b in budgets:
            rows = results[(m, b)]
            cells = []
            for name, _ in FOLDS:
                sub = [r["any"] for r in rows if r["fold"] == name]
                cells.append(f"{100*mean(sub):.1f} (n={len(sub)})")
            lines.append(f"| {m} | {b} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def paired_table(results, budgets=BUDGETS):
    """M2 minus M1 and M2 minus M0 at each budget, with paired bootstrap CI (points)."""
    lines = ["| Budget | M2 - M1 (points) | 95% CI | M2 - M0 (points) | 95% CI |", "|---|---|---|---|---|"]
    for b in budgets:
        a = [r["any"] for r in results[("M2_navtree", b)]]
        d1 = paired_ci(a, [r["any"] for r in results[("M1_flat", b)]])
        d0 = paired_ci(a, [r["any"] for r in results[("M0_recency", b)]])
        lines.append(f"| {b} | {100*d1[0]:+.1f} | [{100*d1[1]:+.1f}, {100*d1[2]:+.1f}] | "
                     f"{100*d0[0]:+.1f} | [{100*d0[1]:+.1f}, {100*d0[2]:+.1f}] |")
    return "\n".join(lines)


def attach_cosines(ctx):
    """Precompute cosines for every probe (used by M3 and the controls)."""
    import numpy as np
    ctx["cos"] = []
    for p in ctx["probes"]:
        arr = ctx["arr"][p["sample_id"]]
        q = np.asarray(p["qvec"], dtype=float)
        q = q / (np.linalg.norm(q) or 1.0)
        ctx["cos"].append((arr["V"] @ q).tolist())
    return ctx
