"""Tests for the diagnostics. Synthetic inputs where the correct answer is known in advance."""
import numpy as np

from thetatree import diagnose


def _ctx(n=40, seed=0, dim=5):
    rng = np.random.default_rng(seed)
    words = rng.integers(2, 60, size=n).tolist()
    sess = sorted(rng.integers(1, 4, size=n).tolist())
    V = rng.normal(size=(n, dim))
    V = V / np.linalg.norm(V, axis=1, keepdims=True)
    a2 = rng.uniform(0, 1, size=n)
    return {"arr": {"c1": {"V": V, "words": words, "sess": sess, "a2": a2}},
            "probes": [{"sample_id": "c1", "evidence_idx": [3, 17]}]}


# Q1: a score equal to log length has Spearman 1 with length.
def test_length_profile_recovers_a_pure_length_score():
    ctx = _ctx()
    lw = np.log1p(np.asarray(ctx["arr"]["c1"]["words"], dtype=float))
    prof = diagnose.length_profile(ctx, ["c1"], {"c1": lw.tolist()})
    assert abs(prof["rho_score_len"] - 1.0) < 1e-9


# Q1b: binned means of a length score increase from the shortest to the longest bin.
def test_bins_of_a_length_score_increase():
    ctx = _ctx()
    w = np.asarray(ctx["arr"]["c1"]["words"], dtype=float)
    rows = diagnose.bin_by_length(ctx, ["c1"], {"c1": w.tolist()}, n_bins=4)
    means = [r["mean_score"] for r in rows]
    assert len(rows) >= 2 and means == sorted(means)
    assert sum(r["n"] for r in rows) == len(w)


# Q2: the train-minus-held gap is zero when both sides use the same scores.
def test_train_held_gap_is_zero_for_identical_profiles():
    ctx = _ctx()
    s = {"c1": ctx["arr"]["c1"]["a2"].tolist()}
    out = diagnose.train_held_profile(ctx, ["c1"], ["c1"], s, s)
    assert abs(out["gap_partial"]) < 1e-12 and abs(out["gap_rho_score_a2"]) < 1e-12


# Q3: an evidence message with the top score sits at percentile 1.0 in its conversation.
def test_evidence_percentile_of_top_scored_evidence_is_one():
    ctx = _ctx()
    sc = np.zeros(40)
    sc[3] = 10.0
    sc[17] = -10.0
    out = diagnose.evidence_percentiles(ctx, [0], {"c1": sc.tolist()})
    assert out["n"] == 2
    assert abs(out["mean"] - (1.0 + 1 / 40) / 2) < 1e-9


# Q4: selection stats count sessions and recall correctly on a hand-made selection.
def test_selection_stats_hand_made():
    ctx = _ctx()
    sess = ctx["arr"]["c1"]["sess"]
    sel = {0: [3, 0, 1]}
    st = diagnose.selection_stats(ctx, [0], sel)
    assert st["recall_any"] == 1.0
    assert st["mean_sessions"] == len({sess[3], sess[0], sess[1]})
    assert st["mean_msgs"] == 3


# Q5: discordance counts probes where only one method hits.
def test_discordance_counts():
    ctx = _ctx()
    sel_a = {0: [3]}
    sel_b = {0: [5]}
    d = diagnose.discordance(ctx, [0], sel_a, sel_b)
    assert d == {"a_only": 1, "b_only": 0, "both": 0, "neither": 0}
    d2 = diagnose.discordance(ctx, [0], {0: [5]}, {0: [5]})
    assert d2["neither"] == 1


# Q6: the residual head returns one finite score per message of the eval conversation.
def test_residual_head_shapes_and_finite():
    ctx = _ctx()
    ctx["arr"]["c2"] = dict(ctx["arr"]["c1"])
    out = diagnose.fit_residual_head(ctx, ["c1"], ["c2"], alpha=1.0)
    assert len(out["c2"]) == 40 and np.all(np.isfinite(out["c2"]))


def _two_conv_ctx():
    """Two conversations, 40 messages of 50 words each; budget 100 fits two messages.
    Evidence is messages 3 and 17. Cosine is flat, so only the radius can pick the evidence."""
    rng = np.random.default_rng(1)
    ctx = {"arr": {}, "probes": [], "cos": []}
    for k, s in enumerate(["c1", "c2"]):
        ctx["arr"][s] = {"V": rng.normal(size=(40, 4)), "words": [50] * 40,
                         "sess": sorted([1] * 20 + [2] * 20), "a2": rng.uniform(0, 1, 40)}
        ctx["probes"].append({"sample_id": s, "evidence_idx": [3, 17], "qvec": None})
        ctx["cos"].append([0.0] * 40)
    return ctx


# Q7: the lambda rule picks the radius weight that finds the evidence when cosine cannot.
def test_choose_lambda_uses_the_radius_when_cosine_is_flat():
    from thetatree import m3
    ctx = _two_conv_ctx()
    # radius = 1 on evidence, 0 elsewhere, for any conversation set (no learning involved)
    def fn(tr, ev):
        return {s: [1.0 if i in (3, 17) else 0.0 for i in range(40)] for s in ev}
    best, table = diagnose.choose_lambda(ctx, ["c1"], [("c1", "c2")], fn, lambdas=[0.0, 0.5], budget=100)
    assert best == 0.5 and table[0.5] > table[0.0]


# Q8: a constant difference has a zero-width bootstrap interval.
def test_paired_bootstrap_constant_difference():
    out = diagnose.paired_bootstrap([0.5, 1.0, 0.0, 1.0], [0.25, 0.75, -0.25, 0.75], n=200, seed=0)
    assert abs(out["diff"] - 0.25) < 1e-12
    assert abs(out["ci"][0] - 0.25) < 1e-12 and abs(out["ci"][1] - 0.25) < 1e-12
