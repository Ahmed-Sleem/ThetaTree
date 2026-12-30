"""Tests for the candidate scorers (research/ARCH_BAKEOFF_CONTRACT.md). Question-oriented, small and fast."""
import numpy as np
import pytest

torch = pytest.importorskip("torch")

from thetatree import archs, bakeoff  # noqa: E402


def _conv(n, seed, dim=6):
    rng = np.random.default_rng(seed)
    V = rng.normal(size=(n, dim))
    V = V / np.linalg.norm(V, axis=1, keepdims=True)
    return {"V": V, "sess": sorted(rng.integers(1, 4, size=n).tolist()),
            "a2": rng.uniform(0, 1, size=n), "words": rng.integers(3, 40, size=n).tolist(),
            "ids": [f"d{i}" for i in range(n)], "age": list(range(n))}


def _ctx(seed=0, n=30):
    return {"arr": {"c1": _conv(n, seed), "c2": _conv(n, seed + 1)}, "probes": [], "cos": []}


# Q1: does the causal adjacency only ever point to earlier messages?
def test_adjacency_only_points_backwards_and_rows_are_normalised():
    V = _conv(25, 1)["V"]
    A = archs.causal_adjacency(V, k=5)
    assert np.allclose(np.triu(A), 0.0), "a message must not use itself or later messages"
    assert np.allclose(A[0], 0.0)
    assert np.allclose(A[1:].sum(axis=1), 1.0)


# Q2: is the transformer causal? Changing later messages must not change earlier scores.
def test_transformer_scores_do_not_depend_on_the_future():
    torch.manual_seed(0)
    model = archs.build_transformer(d_in=7, D=16, layers=2, heads=4).eval()
    x = torch.randn(1, 20, 7)
    base = model(x).detach()
    t = 9
    x2 = x.clone()
    x2[:, t:] = torch.randn(1, 20 - t, 7) * 5
    changed = model(x2).detach()
    assert torch.allclose(base[:, :t], changed[:, :t], atol=1e-5)
    assert not torch.allclose(base[:, t:], changed[:, t:], atol=1e-5)


# Q3: is the graph model causal? Changing later messages must not change earlier scores.
def test_gnn_scores_do_not_depend_on_the_future():
    torch.manual_seed(0)
    V = _conv(20, 2)["V"]
    A = torch.tensor(archs.causal_adjacency(V, k=4), dtype=torch.float32)
    model = archs.build_gnn(d_in=7, H=16).eval()
    x = torch.randn(20, 7)
    base = model(x, A).detach()
    t = 11
    x2 = x.clone()
    x2[t:] = torch.randn(20 - t, 7) * 5
    changed = model(x2, A).detach()
    assert torch.allclose(base[:t], changed[:t], atol=1e-5)


# Q4: does every candidate train and predict with the right shapes, without NaN?
@pytest.mark.parametrize("arch,cfg", [
    ("ridge", {"alpha": 10.0, "balance": False}),
    ("mlp", {"hidden": 8, "wd": 1e-4, "epochs": 2}),
    ("gbm", {"lr": 0.1, "iters": 10}),
    ("transformer", {"wd": 1e-4, "epochs": 1}),
    ("gnn", {"k": 3, "epochs": 1}),
])
def test_each_candidate_fits_and_predicts(arch, cfg):
    ctx = _ctx()
    out = archs.fit_predict(arch, cfg, ctx, ["c1"], ["c2"], seed=0)
    assert set(out) == {"train", "eval"}
    assert len(out["eval"]["c2"]) == 30 and len(out["train"]["c1"]) == 30
    assert all(np.isfinite(v) for v in out["eval"]["c2"])


# Q5: does the pass rule give BEATS_RIDGE only when all three conditions hold?
def _fold(name, pair, rho, gap, radii_shape):
    """One fake fold. radii_shape 'up' rises with a2 (rho +1), 'down' falls (rho -1)."""
    a2 = np.linspace(0, 1, 4)
    rad = [0.1, 0.2, 0.3, 0.4] if radii_shape == "up" else [0.4, 0.3, 0.2, 0.1]
    ctx_part = {s_: {"a2": a2, "radii": rad} for s_ in pair}
    per_seed = [{"seed": 0, "rho_heldout": rho, "rho_train": rho + gap, "gap": gap, "recall100": 0.2,
                 "per_conv_rho": {s_: rho for s_ in pair}, "radii": {s_: rad for s_ in pair}}]
    return ({"fold": name, "pair": list(pair), "choice": {"cfg": {}, "inner_rho": 0.0}, "n_probes": 10,
             "rho_length_heldout": 0.0, "length_radii": {s_: rad for s_ in pair}, "per_seed": per_seed}, ctx_part)


PAIRS = [("a1", "a2"), ("b1", "b2"), ("c1", "c2"), ("d1", "d2"), ("e1", "e2")]
FOLDS5 = ["F1", "F2", "F3", "F4", "F5"]


def _build(shape, rho, gap):
    frs, ctx = [], {"arr": {}}
    for f, p in zip(FOLDS5, PAIRS):
        fr, part = _fold(f, p, rho, gap, shape)
        frs.append(fr)
        ctx["arr"].update(part)
    return frs, ctx


def test_pass_rule_gives_beats_ridge_only_when_margin_folds_and_gap_hold():
    ridge_frs, ridge_ctx = _build("down", 0.35, 0.02)
    # mlp rises with a2 (big margin) and the gap is small: must be BEATS_RIDGE
    good_frs, good_ctx = _build("up", 0.90, 0.02)
    # each candidate is summarised on its own context (its radii live there)
    res_good = bakeoff.summarise(good_ctx, {"ridge": ridge_frs, "mlp": good_frs}, FOLDS5)
    assert res_good["mlp"]["verdict"] == "BEATS_RIDGE"
    # same margin but a gap above 0.10 must block the verdict
    bad_frs, bad_ctx = _build("up", 0.90, 0.30)
    res_bad = bakeoff.summarise(bad_ctx, {"ridge": ridge_frs, "mlp": bad_frs}, FOLDS5)
    assert res_bad["mlp"]["verdict"] == "NO"
    # no margin (same radii as ridge) must not pass
    same_frs, same_ctx = _build("down", 0.35, 0.02)
    res_same = bakeoff.summarise(same_ctx, {"ridge": ridge_frs, "mlp": same_frs}, FOLDS5)
    assert res_same["mlp"]["verdict"] == "NO"
