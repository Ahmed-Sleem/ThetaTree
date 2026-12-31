"""Q: Does the locked model run on a GPU and train without NaN? (skipped when no CUDA GPU)"""
import sys
import os

import numpy as np
import pytest

torch = pytest.importorskip("torch")
if not torch.cuda.is_available():
    pytest.skip("no CUDA GPU in this run (Kaggle GPU runs this)", allow_module_level=True)
sys.path.insert(0, os.path.dirname(__file__))
from thetatree import dyn_model as MOD  # noqa: E402
from thetatree import dyn_train as T  # noqa: E402
from thetatree.dyn_protocol import lower_mask  # noqa: E402


def _conv(n, rng, d=384):
    Y = np.full((n, n), np.nan)
    m = lower_mask(n)
    Y[m] = rng.integers(0, 11, m.sum())
    return {"sample": f"g{n}_{rng.integers(1e6)}", "n": n, "Y": Y,
            "E": torch.tensor(rng.normal(size=(n, d)), dtype=torch.float32),
            "L": torch.tensor(rng.random(n), dtype=torch.float32)}


def test_forward_on_gpu_is_finite_and_bounded():
    dev = "cuda"
    m = MOD.build_scorer("attn", d_in=384, chunk=64).to(dev).eval()
    rng = np.random.default_rng(0)
    c = _conv(120, rng)
    with torch.no_grad():
        y = m(c["E"].to(dev), c["L"].to(dev))
    tri = torch.tril(torch.ones(120, 120, dtype=torch.bool, device=dev))
    assert torch.isfinite(y[tri]).all()
    assert float(y[tri].min()) >= 0.0 and float(y[tri].max()) <= 10.0
    assert str(y.device).startswith("cuda")


def test_fit_on_gpu_runs_and_returns_history():
    rng = np.random.default_rng(1)
    train = [_conv(60, rng) for _ in range(3)]
    dev_set = [_conv(60, rng)]
    class_w = T.bin_class_weights([c["Y"] for c in train])
    model, info = T.fit(lambda: MOD.build_scorer("attn", d_in=384, chunk=32), train, dev_set,
                        lambda c: c["E"], class_w, seed=0, max_epochs=2, patience=5)
    assert len(info["history"]) >= 1
    assert np.isfinite(info["best_dev_spearman"]) or info["best_dev_spearman"] == -np.inf
    assert next(model.parameters()).is_cuda
