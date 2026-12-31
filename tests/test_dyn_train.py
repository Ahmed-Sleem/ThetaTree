"""Q: Do class weights, early stopping, the bootstrap and the pass rule follow the spec? (torch parts skip)"""
import numpy as np
import pytest

from thetatree import dyn_train as T
from thetatree.dyn_protocol import lower_mask


def _tri(vals):
    n = int(round((np.sqrt(8 * len(vals) + 1) - 1) / 2))
    Y = np.full((n, n), np.nan)
    Y[np.tril_indices(n)] = vals
    return Y


def test_class_weights_are_inverse_frequency_on_the_training_pool():
    # training pool: 10 pairs. bins: 0-3 -> 6, 4-6 -> 1, 7-8 -> 0 (floored to 1), 9-10 -> 3
    train = [_tri(np.array([0, 0, 0, 0, 0, 0, 5, 10, 10, 10], dtype=float))]
    w = T.bin_class_weights(train)
    assert np.allclose(w, [10 / (4 * 6), 10 / 4, 10 / 4, 10 / (4 * 3)])
    # the weights only see the list passed in: a different (dev) pool gives different weights
    dev_like = [_tri(np.zeros(55))]
    assert not np.allclose(T.bin_class_weights(dev_like), w)


def test_pass_rule_requires_every_check():
    ok = dict(model_pooled=0.55, best_control_pooled=0.40, ci_lo=0.02, folds_model_wins=4,
              bias_by_bin={"0-3": 0.2, "4-6": -0.5, "7-8": 0.1, "9-10": 0.9},
              overfit_gap=0.05, length_partial_ci=(0.01, 0.2))
    passed, checks = T.pass_rule(**ok)
    assert passed and all(checks.values())
    for key, bad in [("best_control_pooled", 0.48), ("ci_lo", -0.01), ("folds_model_wins", 2),
                     ("overfit_gap", 0.2), ("length_partial_ci", (-0.1, 0.2))]:
        args = dict(ok)
        args[key] = bad
        assert not T.pass_rule(**args)[0], key
    args = dict(ok)
    args["bias_by_bin"] = {"0-3": 1.5, "4-6": 0, "7-8": 0, "9-10": 0}
    assert not T.pass_rule(**args)[0]


def test_paired_bootstrap_is_zero_centred_for_identical_arms():
    rng = np.random.default_rng(0)
    convs = []
    for _ in range(6):
        y = rng.integers(0, 11, 200).astype(float)
        convs.append((y + rng.normal(size=200), y))
    lo, hi = T.paired_bootstrap_ci(convs, convs, B=200)
    assert lo <= 0.0 <= hi


def test_control_only_arm_cannot_pass():
    passed, checks = T.pass_rule(0.3, 0.3, -0.1, 0, {"0-3": 0.0}, 0.0, (-0.1, 0.1))
    assert not passed


torch = pytest.importorskip("torch")
from thetatree import dyn_model as MOD  # noqa: E402


def _conv(n, rng, d=16):
    t = np.arange(n)[:, None]
    i = np.arange(n)[None, :]
    # signal: newer messages are more reused (ties to recency), plus noise
    Y = np.full((n, n), np.nan)
    rec = 10.0 * (i + 1) / (t + 1)
    vals = np.clip(np.rint(rec + rng.normal(scale=0.7, size=(n, n))), 0, 10)
    Y[lower_mask(n)] = vals[lower_mask(n)]
    E = torch.tensor(rng.normal(size=(n, d)), dtype=torch.float32)
    L = torch.tensor(rng.random(n), dtype=torch.float32)
    return {"sample": f"c{n}{rng.integers(1e6)}", "n": n, "Y": Y, "E": E, "L": L}


def test_fit_learns_a_recency_signal_on_held_out_conversations():
    rng = np.random.default_rng(0)
    train = [_conv(14, rng) for _ in range(4)]
    dev = [_conv(14, rng) for _ in range(2)]
    class_w = T.bin_class_weights([c["Y"] for c in train])
    model, info = T.fit(lambda: MOD.build_scorer("attn", d_in=16, chunk=8), train, dev, lambda c: c["E"],
                        class_w, seed=0, max_epochs=60, patience=60)
    assert info["best_dev_spearman"] > 0.3
    assert len(info["history"]) >= 1


def test_chunked_gradient_equals_full_loss_gradient():
    """fit() backpropagates chunk by chunk. It must give the same gradient as one full-loss backward."""
    torch = pytest.importorskip("torch")
    from thetatree import dyn_model as MOD2
    rng = np.random.default_rng(5)
    c = _conv(10, rng, d=16)
    cw = torch.tensor([0.7, 1.3, 2.0, 0.5])
    tri = torch.tril(torch.ones(10, 10, dtype=torch.bool))
    Y = torch.tensor(c["Y"], dtype=torch.float32)
    y_all = torch.nan_to_num(Y, nan=0.0)
    bins = torch.bucketize(y_all, torch.tensor([3.5, 6.5, 8.5]))
    w_all = cw[bins].masked_fill(~tri, 0.0)
    W = w_all.sum()
    torch.manual_seed(0)
    a = MOD2.build_scorer("attn", d_in=16, chunk=3).eval()
    b = MOD2.build_scorer("attn", d_in=16, chunk=3).eval()
    b.load_state_dict(a.state_dict())
    # full loss
    pred = a(c["E"], c["L"])
    p = pred.masked_fill(~tri, 0.0)
    ((w_all * (p - y_all) ** 2).sum() / W).backward()
    # chunked accumulation, as in fit()
    for t_idx, pc in b.forward_chunks(c["E"], c["L"]):
        m = tri[t_idx]
        pp = pc.masked_fill(~m, 0.0)
        (((w_all[t_idx] * (pp - y_all[t_idx]) ** 2).sum()) / W).backward()
    for (na, pa), (nb, pb) in zip(a.named_parameters(), b.named_parameters()):
        if pa.grad is None:
            assert pb.grad is None
            continue
        assert torch.allclose(pa.grad, pb.grad, atol=1e-5), na
