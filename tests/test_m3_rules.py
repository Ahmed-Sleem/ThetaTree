"""Q: Do the M3 rules hold: causal radius, lambda 0 equals flat similarity, budget, leak guard,
controls, and the two rules of the contract (§13.4, T2)?"""
import numpy as np
import pytest
from thetatree import analysis, m3
from thetatree.baselines import flat_similarity
from thetatree.radius import causal_radius
from thetatree.retrieve import cosine


def _conv(n, seed, dim=6):
    rng = np.random.default_rng(seed)
    V = rng.normal(size=(n, dim))
    V /= np.linalg.norm(V, axis=1, keepdims=True)
    words = [int(w) for w in rng.integers(2, 12, size=n)]
    sess = sorted(int(s) for s in rng.integers(1, 4, size=n))
    return {"V": V, "sess": sess, "a2": rng.random(n), "age": list(range(n - 1, -1, -1)),
            "words": words, "ids": [f"d{i}" for i in range(n)]}


def _ctx(seed=0, n=40, nprobe=6):
    arr = {"c1": _conv(n, seed), "c2": _conv(n, seed + 1)}
    rng = np.random.default_rng(seed + 9)
    probes = []
    for k in range(nprobe):
        sid = "c1" if k % 2 == 0 else "c2"
        ev = sorted(rng.choice(n, size=2, replace=False).tolist())
        probes.append({"sample_id": sid, "qvec": rng.normal(size=6).tolist(),
                       "evidence_idx": ev, "fold": "F1"})
    ctx = {"arr": arr, "probes": probes}
    ctx["cos"] = []
    for p in probes:
        q = np.asarray(p["qvec"]) / np.linalg.norm(p["qvec"])
        ctx["cos"].append((arr[p["sample_id"]]["V"] @ q).tolist())
    return ctx


def test_radius_of_earlier_messages_does_not_change_when_later_ones_arrive():
    # Q: under a fixed head, is each radius a function of earlier messages only?
    rng = np.random.default_rng(3)
    sess = [1] * 15 + [2] * 15
    raws = rng.normal(size=30).tolist()
    full = causal_radius(sess, raws)
    short = causal_radius(sess[:20], raws[:20])
    assert full[:20] == short


def test_lambda_zero_selects_exactly_what_flat_similarity_selects():
    # Q: is M3 with lambda = 0 the same as flat similarity M1 on the same pool and budget?
    ctx = _ctx()
    for pi, p in enumerate(ctx["probes"]):
        arr = ctx["arr"][p["sample_id"]]
        radii = {p["sample_id"]: [0.9] * len(arr["words"])}
        for B in [5, 20, 60]:
            sel = m3.scored(ctx, pi, radii, 0.0, B)
            flat = flat_similarity(arr["V"].tolist(), arr["words"],
                                   (np.asarray(p["qvec"]) / np.linalg.norm(p["qvec"])).tolist(), B)
            assert sel == flat


def test_budget_is_never_exceeded_by_m3_scoring():
    # Q: for any lambda and budget, do the selected messages fit in the budget?
    ctx = _ctx(seed=4)
    radii = {"c1": m3.zsig(ctx["arr"]["c1"]["a2"]), "c2": m3.zsig(ctx["arr"]["c2"]["a2"])}
    for lam in m3.LAMBDAS:
        for B in [0, 7, 50, 400]:
            for pi, p in enumerate(ctx["probes"]):
                sel = m3.scored(ctx, pi, radii, lam, B)
                assert sum(ctx["arr"][p["sample_id"]]["words"][i] for i in sel) <= B


def test_training_on_a_held_out_conversation_is_refused():
    # Q: does the leak guard stop a held-out conversation from entering the training pool?
    with pytest.raises(ValueError):
        m3.check_disjoint(["conv-26", "conv-30"], ["conv-30", "conv-44"])
    m3.check_disjoint(["conv-26"], ["conv-30"])


def test_zsig_is_in_unit_interval_and_monotone():
    # Q: is the within-conversation radius in (0, 1) and increasing in the value?
    r = m3.zsig([3.0, 1.0, 2.0, 5.0])
    assert all(0.0 < x < 1.0 for x in r)
    assert r[1] < r[2] < r[0] < r[3]


def test_age_control_prefers_newer_messages():
    # Q: does the recency control give higher radius to newer (smaller age) messages?
    ctx = _ctx()
    rc = m3.control_radii(ctx, ["c1"], "age")["c1"]
    ages = ctx["arr"]["c1"]["age"]
    newest, oldest = ages.index(min(ages)), ages.index(max(ages))
    assert rc[newest] > rc[oldest]


def test_shuffled_control_keeps_the_values_and_changes_the_order():
    # Q: is the shuffled control the same multiset of radii, in a different order?
    ctx = _ctx()
    base = {"c1": m3.zsig(ctx["arr"]["c1"]["a2"]), "c2": m3.zsig(ctx["arr"]["c2"]["a2"])}
    sh = m3.control_radii(ctx, ["c1", "c2"], "shuffled", m3_radii=base, seed=5)
    assert sorted(sh["c1"]) == sorted(base["c1"]) and sh["c1"] != base["c1"]


def test_pass_rule_needs_three_of_five_folds():
    # Q: does the rival test (§13.4) pass only when M3 beats the best rival by 3 points
    #    in at least three folds, with CI above 0?
    def build(folds_hit):
        probes = []
        from thetatree.locomo import FOLDS
        for name, _ in FOLDS:
            for _ in range(10):
                probes.append({"fold": name, "sample_id": "x", "evidence_idx": [0]})
        ctx = {"probes": probes}
        table = {m: {B: [(0.0, 0.0)] * len(probes) for B in analysis.BUDGETS} for m in analysis.RIVALS}
        table[analysis.M3] = {B: [(0.0, 0.0)] * len(probes) for B in analysis.BUDGETS}
        names = [n for n, _ in FOLDS]
        for i, p in enumerate(probes):
            if p["fold"] in names[:folds_hit]:
                table[analysis.M3][100][i] = (1.0, 1.0)
        return ctx, table

    boot = analysis.boot_indices(50, n_boot=50)
    for hits, expect in [(5, True), (3, True), (2, False)]:
        ctx, table = build(hits)
        pooled = analysis.pooled_stats(ctx, table, boot)
        out = analysis.t1_t3(ctx, table, pooled, boot)
        assert out["folds_meeting_3"] == hits
        assert out["PASS"] is expect


def test_partial_correlation_is_undefined_when_one_variable_is_explained_by_the_covariate():
    # Q: if x is an exact function of z, is the partial correlation of x and y undefined?
    from thetatree.metrics import partial_spearman
    assert np.isnan(partial_spearman([1, 2, 3, 4], [1, 2, 3, 4], [4, 3, 2, 1]))


def test_radius_equal_to_label_passes_t2_margin():
    # Q: a radius that equals the usefulness label beats the simple controls by at least 0.05?
    rng = np.random.default_rng(8)
    n = 80
    y = rng.random(n)
    messages = []
    for i in range(n):
        messages.append({"sid": "c1", "fold": "F1", "dia_id": f"d{i}", "radius": float(y[i]),
                         "a2": float(y[i]), "age": int(rng.integers(0, 400)),
                         "words": int(rng.integers(2, 40)), "shuffled": float(rng.random())})
    out = analysis.t2_radius(messages, analysis.boot_indices(n, n_boot=20))
    assert out["margin"] >= 0.05 and out["rho"] > 0.9
