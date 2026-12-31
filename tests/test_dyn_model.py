"""Q: Is the locked model (causal re-run attention) causal, padding-safe, bounded 0..10, and small?
Torch is required; the file is skipped without it."""
import numpy as np
import pytest

torch = pytest.importorskip("torch")
from thetatree import dyn_model as MOD  # noqa: E402
from thetatree.dyn_protocol import age_matrix, N_AGE_BUCKETS  # noqa: E402


def _inputs(n, d=20, seed=0):
    g = torch.Generator().manual_seed(seed)
    E = torch.randn(n, d, generator=g)
    L = torch.rand(n, generator=g)
    return E, L


def _model(seed=0):
    torch.manual_seed(seed)
    return MOD.build_scorer("attn", d_in=20, chunk=4).eval()


def test_only_attn_is_kept():
    with pytest.raises(ValueError):
        MOD.build_scorer("mamba")
    with pytest.raises(ValueError):
        MOD.build_scorer("gru")


def test_output_shape_and_range_and_nan_above_diagonal():
    n = 11
    y = _model()(*_inputs(n)).detach()
    assert y.shape == (n, n)
    tri = torch.tril(torch.ones(n, n, dtype=torch.bool))
    assert torch.isfinite(y[tri]).all()
    assert float(y[tri].min()) >= 0.0 and float(y[tri].max()) <= 10.0
    assert torch.isnan(y[~tri]).all()


def test_row_t_ignores_later_messages():
    m = _model()
    n, k = 16, 9
    E, L = _inputs(n)
    full = m(E, L).detach()
    E2, L2 = E.clone(), L.clone()
    E2[k:] = torch.randn(n - k, 20)
    L2[k:] = 0.9
    changed = m(E2, L2).detach()
    # every step t < k sees only messages 0..t < k, so its row must be identical
    assert torch.allclose(full[:k, :k], changed[:k, :k], atol=1e-5, equal_nan=True)


def test_one_message_at_a_time_matches_full_run():
    # the prefix protocol: feeding messages 0..t alone gives the same row t
    m = _model(seed=1)
    n = 9
    E, L = _inputs(n, seed=3)
    full = m(E, L).detach()
    for t in range(n):
        pref = m(E[: t + 1], L[: t + 1]).detach()
        assert torch.allclose(pref[t, : t + 1], full[t, : t + 1], atol=1e-5, equal_nan=True)


def test_chunking_does_not_change_outputs():
    torch.manual_seed(2)
    a = MOD.build_scorer("attn", d_in=20, chunk=3).eval()
    b = MOD.build_scorer("attn", d_in=20, chunk=50).eval()
    b.load_state_dict(a.state_dict())
    E, L = _inputs(13, seed=4)
    ya, yb = a(E, L).detach(), b(E, L).detach()
    tri = torch.tril(torch.ones(13, 13, dtype=torch.bool))
    assert torch.allclose(ya, yb, atol=1e-5, equal_nan=True)


def test_age_bucket_inside_model_matches_numpy_helper():
    m = _model()
    n = 300
    t = torch.arange(n)[:, None]
    j = torch.arange(n)[None, :]
    age = (t - j).clamp(min=0).float()
    got = torch.bucketize(age, m.enc.layers[0].self_attn.in_proj_weight.new_tensor(MOD.AGE_EDGES), right=True)
    want = age_matrix(n)
    tri = (j <= t)
    assert np.array_equal(got[tri].numpy(), want[tri.numpy()])
    assert int(got.max()) == N_AGE_BUCKETS - 1


def test_model_is_small():
    m = MOD.build_scorer("attn", d_in=384)
    n_params = sum(p.numel() for p in m.parameters() if p.requires_grad)
    assert n_params < 50_000, n_params
    assert n_params > 5_000, n_params  # not trivially empty


def test_gradients_flow_to_all_trainable_parts():
    m = MOD.build_scorer("attn", d_in=20, chunk=4).train()
    E, L = _inputs(8)
    y = m(E, L)
    tri = torch.tril(torch.ones(8, 8, dtype=torch.bool))
    loss = (torch.nan_to_num(y)[tri] ** 2).mean()
    loss.backward()
    assert m.inp.weight.grad is not None and float(m.inp.weight.grad.abs().sum()) > 0
    assert m.head.weight.grad is not None and float(m.head.weight.grad.abs().sum()) > 0
