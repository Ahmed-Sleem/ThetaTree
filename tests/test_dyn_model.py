"""Q: Is the v4 model causal, bounded to 0..10, and small? (needs torch; skipped without it)"""
import pytest

torch = pytest.importorskip("torch")
from thetatree import dyn_model as MOD  # noqa: E402


def _inputs(n, d=20, seed=0):
    g = torch.Generator().manual_seed(seed)
    E = torch.randn(n, d, generator=g)
    L = torch.rand(n, generator=g)
    t = torch.arange(n)[:, None]
    i = torch.arange(n)[None, :]
    from thetatree.dyn_protocol import age_matrix
    age = torch.tensor(age_matrix(n))
    return E, L, age


@pytest.mark.parametrize("arch", ["gru", "mamba"])
def test_output_is_0_to_10(arch):
    m = MOD.build_scorer(arch, d_in=20).eval()
    y = m(*_inputs(15))
    assert float(y.detach().min()) >= 0.0 and float(y.detach().max()) <= 10.0


@pytest.mark.parametrize("arch", ["gru", "mamba"])
def test_prefix_protocol_row_t_ignores_later_messages(arch):
    torch.manual_seed(0)
    m = MOD.build_scorer(arch, d_in=20).eval()
    n = 20
    E, L, age = _inputs(n)
    full = m(E, L, age)
    E2, L2 = E.clone(), L.clone()
    E2[12:] = torch.randn(n - 12, 20)
    L2[12:] = 0.9
    changed = m(E2, L2, age)
    assert torch.allclose(full[:12, :12], changed[:12, :12], atol=1e-6)


@pytest.mark.parametrize("arch", ["gru", "mamba"])
def test_running_one_message_at_a_time_matches_full_run(arch):
    # The spec's prefix protocol: step t sees messages 0..t only. Feeding the prefix must give row t.
    torch.manual_seed(1)
    m = MOD.build_scorer(arch, d_in=20).eval()
    n = 9
    E, L, age = _inputs(n, seed=3)
    full = m(E, L, age)
    for t in range(n):
        pref = m(E[: t + 1], L[: t + 1], age[: t + 1, : t + 1])
        assert torch.allclose(pref[t], full[t, : t + 1], atol=1e-6)


def test_gru_hidden_is_32_and_mamba_is_state16_width32():
    gru = MOD.build_scorer("gru", d_in=384)
    assert gru.seq.hidden_size == 32
    mb = MOD.build_scorer("mamba", d_in=384)
    assert mb.seq.state == 16 and mb.seq.C.out_features == 32 and mb.seq.inp.out_features == 32


@pytest.mark.parametrize("arch", ["gru", "mamba"])
def test_model_is_small(arch):
    m = MOD.build_scorer(arch, d_in=384)
    n_params = sum(p.numel() for p in m.parameters() if p.requires_grad)
    assert n_params < 50_000, n_params
