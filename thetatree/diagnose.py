"""Diagnostics for the 'why' questions (research/ARCH_BAKEOFF_CONTRACT.md, section 8).

Each function answers one question and returns plain numbers:
  * length_profile / bin_by_length / train_held_profile: does a score track message length,
    and is that dependence stronger on training data than on held-out data (overfit)?
  * evidence_percentiles: where do evidence messages sit inside their own conversation,
    by radius and by the usefulness label A2?
  * selection_stats / discordance: what does each method's selected set look like, and on
    which probes do two methods disagree?
  * fit_residual_head: a candidate fix. Remove the length part of the target before fitting.
No label is used at inference; labels are only used to measure.
"""
import numpy as np

from thetatree import m3
from thetatree.length_head import fit_ridge, predict
from thetatree.metrics import spearman, partial_spearman


def _logw(ctx, sids):
    return np.concatenate([np.log1p(np.asarray(ctx["arr"][s]["words"], dtype=float)) for s in sids])


def _a2(ctx, sids):
    return np.concatenate([np.asarray(ctx["arr"][s]["a2"], dtype=float) for s in sids])


def _scores(sids, scores_by_sid):
    return np.concatenate([np.asarray(scores_by_sid[s], dtype=float) for s in sids])


def length_profile(ctx, sids, scores_by_sid):
    """Spearman of the score with length, with A2, and the partial correlation with A2 given length."""
    sids = list(sids)
    x = _scores(sids, scores_by_sid)
    a2 = _a2(ctx, sids)
    lw = _logw(ctx, sids)
    return {
        "n": int(len(x)),
        "rho_score_len": spearman(x.tolist(), lw.tolist()),
        "rho_a2_len": spearman(a2.tolist(), lw.tolist()),          # how length-linked the label itself is
        "rho_score_a2": spearman(x.tolist(), a2.tolist()),
        "partial_score_a2_given_len": partial_spearman(x.tolist(), a2.tolist(), lw.tolist()),
    }


def bin_by_length(ctx, sids, scores_by_sid, n_bins=5):
    """Mean score and mean A2 in length quantile bins (pooled over the conversations)."""
    sids = list(sids)
    x = _scores(sids, scores_by_sid)
    a2 = _a2(ctx, sids)
    words = np.concatenate([np.asarray(ctx["arr"][s]["words"], dtype=float) for s in sids])
    edges = np.unique(np.quantile(words, np.linspace(0, 1, n_bins + 1)))
    idx = np.clip(np.searchsorted(edges, words, side="right") - 1, 0, len(edges) - 2)
    rows = []
    for b in range(len(edges) - 1):
        m = idx == b
        if not m.any():
            continue
        rows.append({"bin": b, "words_lo": float(edges[b]), "words_hi": float(edges[b + 1]),
                     "n": int(m.sum()), "mean_score": float(x[m].mean()), "mean_a2": float(a2[m].mean())})
    return rows


def train_held_profile(ctx, train_sids, held_sids, scores_train, scores_held):
    """Length dependence on training data vs held-out data. A big train-minus-held gap
    in the partial correlation means the scorer learned length-related structure that does not
    carry over (overfit to the training conversations)."""
    tr = length_profile(ctx, train_sids, scores_train)
    ho = length_profile(ctx, held_sids, scores_held)
    return {
        "train": tr,
        "held": ho,
        "gap_rho_score_a2": tr["rho_score_a2"] - ho["rho_score_a2"],
        "gap_partial": tr["partial_score_a2_given_len"] - ho["partial_score_a2_given_len"],
        "gap_rho_score_len": tr["rho_score_len"] - ho["rho_score_len"],
    }


def evidence_percentiles(ctx, probe_idxs, scores_by_sid):
    """Percentile (0..1) of each evidence message's score inside its own conversation.
    Use scores_by_sid = radius for the radius, or the A2 values for the label."""
    pcts = []
    for pi in probe_idxs:
        p = ctx["probes"][pi]
        s = p["sample_id"]
        sc = np.asarray(scores_by_sid[s], dtype=float)
        for e in p["evidence_idx"]:
            pcts.append(float((sc <= sc[e]).mean()))
    if not pcts:
        return {"n": 0, "mean": float("nan"), "median": float("nan"), "frac_top_quartile": float("nan")}
    arr = np.asarray(pcts)
    return {"n": int(len(arr)), "mean": float(arr.mean()), "median": float(np.median(arr)),
            "frac_top_quartile": float((arr >= 0.75).mean())}


def selection_stats(ctx, probe_idxs, sel_by_probe):
    """What a method's selected sets look like: recall of any evidence, how many sessions they
    span, how many words they use, and whether an evidence session is covered at all."""
    any_hit, n_sess, n_msgs, words, sess_cov = [], [], [], [], []
    for pi in probe_idxs:
        p = ctx["probes"][pi]
        s = p["sample_id"]
        arr = ctx["arr"][s]
        sel = list(sel_by_probe[pi])
        chosen = set(sel)
        ev = p["evidence_idx"]
        any_hit.append(float(any(e in chosen for e in ev)))
        n_sess.append(len({arr["sess"][i] for i in sel}))
        n_msgs.append(len(sel))
        words.append(sum(arr["words"][i] for i in sel))
        ev_sess = {arr["sess"][e] for e in ev}
        sess_cov.append(float(any(arr["sess"][i] in ev_sess for i in sel)))
    n = max(1, len(probe_idxs))
    return {"n_probes": len(probe_idxs), "recall_any": sum(any_hit) / n,
            "mean_sessions": sum(n_sess) / n, "mean_msgs": sum(n_msgs) / n,
            "mean_words": sum(words) / n, "evidence_session_covered": sum(sess_cov) / n}


def discordance(ctx, probe_idxs, sel_a, sel_b):
    """Probes where method A hits and B misses, and the reverse (any-evidence recall)."""
    a_only = b_only = both = neither = 0
    for pi in probe_idxs:
        ev = ctx["probes"][pi]["evidence_idx"]
        ha = any(e in set(sel_a[pi]) for e in ev)
        hb = any(e in set(sel_b[pi]) for e in ev)
        if ha and hb:
            both += 1
        elif ha:
            a_only += 1
        elif hb:
            b_only += 1
        else:
            neither += 1
    return {"a_only": a_only, "b_only": b_only, "both": both, "neither": neither}


def fit_residual_head(ctx, train_sids, eval_sids, alpha):
    """Candidate fix: take the length part out of the target first.
    1) OLS of A2 on [1, log words] over the training messages.
    2) Ridge on the MiniLM vector V fitted to the residual A2 - prediction.
    Returns {sid: raw score} for eval_sids. The length term is not an input at scoring time."""
    train_sids = list(train_sids)
    lw = _logw(ctx, train_sids)
    y = _a2(ctx, train_sids)
    Z = np.column_stack([np.ones_like(lw), lw])
    coef, *_ = np.linalg.lstsq(Z, y, rcond=None)
    resid = y - Z @ coef
    X = np.vstack([ctx["arr"][s]["V"] for s in train_sids])
    beta, intercept = fit_ridge(X, resid, alpha, None)
    return {s: predict(beta, intercept, ctx["arr"][s]["V"]).tolist() for s in eval_sids}


def m3_radii_and_lambda(ctx, train_sids, held_sids, inner_pairs):
    """The M3 pipeline (nested selection, refit on all training conversations), without controls.
    Returns (radii_by_sid for held_sids, chosen lambda, chosen config)."""
    best, _ = m3.select_m3(ctx, list(train_sids), inner_pairs)
    head = m3.train_head(ctx, list(train_sids), best["alpha"], best["balance"])
    return m3.radii_for(ctx, head, list(held_sids)), best["lam"], best


BUDGETS_DIAG = (50, 100, 200, 400)


def fold_diagnostics(ctx, train_sids, held_sids, inner_pairs, neural_radii=None, budgets=BUDGETS_DIAG):
    """All diagnostics for one outer fold. Returns (plain dict, radii dicts for pooling).

    neural_radii: {arch: {sid: [radius per message]}} for the held-out conversations (from the bake-off).
    """
    from thetatree import evaluate
    train_sids, held_sids = list(train_sids), list(held_sids)
    m3.check_disjoint(train_sids, held_sids)
    radii, lam, cfg = m3_radii_and_lambda(ctx, train_sids, held_sids, inner_pairs)
    head = m3.train_head(ctx, train_sids, cfg["alpha"], cfg["balance"])
    radii_train = m3.radii_for(ctx, head, train_sids)
    resid_held = fit_residual_head(ctx, train_sids, held_sids, cfg["alpha"])
    resid_train = fit_residual_head(ctx, train_sids, train_sids, cfg["alpha"])
    a2_held = {s: ctx["arr"][s]["a2"].tolist() for s in held_sids}

    idxs = m3.probes_of(ctx, held_sids)
    scores_held = {"M3_radius": radii, "residual_head": resid_held, "A2_label": a2_held}
    scores_held.update(neural_radii or {})

    sel = {"M1_flat": {}, "M2_navtree": {}, "M3_radius": {}}
    per_budget = {}
    for B in budgets:
        cache2, cache1 = {}, {}
        for pi in idxs:
            p = ctx["probes"][pi]
            sel["M1_flat"][pi] = evaluate.select("M1_flat", ctx, p, B, cache1)
            sel["M2_navtree"][pi] = evaluate.select("M2_navtree", ctx, p, B, cache2)
            sel["M3_radius"][pi] = m3.scored(ctx, pi, radii, lam, B)
        per_budget[B] = {
            "stats": {m: selection_stats(ctx, idxs, sel[m]) for m in sel},
            "m2_vs_m3": discordance(ctx, idxs, sel["M2_navtree"], sel["M3_radius"]),
            "m3_vs_m1": discordance(ctx, idxs, sel["M3_radius"], sel["M1_flat"]),
        }

    out = {
        "lambda_m3": lam,
        "m3_choice": cfg,
        "per_budget": per_budget,
        "evidence_radius": evidence_percentiles(ctx, idxs, radii),
        "evidence_a2": evidence_percentiles(ctx, idxs, a2_held),
        "held_profiles": {k: length_profile(ctx, held_sids, v) for k, v in scores_held.items()},
        "length_bins_M3": bin_by_length(ctx, held_sids, radii),
        "length_bins_A2": bin_by_length(ctx, held_sids, a2_held),
        "train_held_M3": train_held_profile(ctx, train_sids, held_sids, radii_train, radii),
        "train_held_residual": train_held_profile(ctx, train_sids, held_sids, resid_train, resid_held),
    }
    radii_out = {"M3_radius": radii, "residual_head": resid_held}
    return out, radii_out
