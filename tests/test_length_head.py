"""Q: Is the length head a correct weighted ridge, and are class-balance weights fair?"""
import numpy as np
import pytest
from thetatree.length_head import fit_ridge, predict, balance_weights


def test_ridge_recovers_an_exact_linear_relation():
    # Q: with alpha = 0 and noiseless linear targets, does the fit return the true weights?
    rng = np.random.default_rng(0)
    X = rng.normal(size=(50, 4))
    w_true = np.array([0.5, -1.0, 2.0, 0.0])
    y = X @ w_true + 0.7
    beta, b = fit_ridge(X, y, alpha=0.0)
    assert np.allclose(beta, w_true, atol=1e-8) and abs(b - 0.7) < 1e-8


def test_huge_alpha_shrinks_to_the_mean():
    # Q: with a very large penalty, do the weights go to zero and the intercept to the mean?
    rng = np.random.default_rng(1)
    X = rng.normal(size=(40, 3))
    y = rng.random(40)
    beta, b = fit_ridge(X, y, alpha=1e12)
    assert np.allclose(beta, 0.0, atol=1e-6) and abs(b - y.mean()) < 1e-6


def test_uniform_weights_equal_unweighted_fit():
    # Q: does passing equal weights give the same fit as no weights?
    rng = np.random.default_rng(2)
    X = rng.normal(size=(30, 2))
    y = rng.random(30)
    a = fit_ridge(X, y, 1.0)
    b = fit_ridge(X, y, 1.0, weights=np.ones(30))
    assert np.allclose(a[0], b[0]) and abs(a[1] - b[1]) < 1e-10


def test_balance_weights_equalise_bins_within_each_conversation():
    # Q: inside each conversation, does every radius bin carry the same total weight?
    conv = np.array([0] * 10 + [1] * 10)
    y = np.array([0.1] * 9 + [0.9] + [0.1] * 9 + [0.9])
    w = balance_weights(conv, y)
    assert abs(w.mean() - 1.0) < 1e-12
    for c in (0, 1):
        lo = w[(conv == c) & (y < 0.5)].sum()
        hi = w[(conv == c) & (y > 0.5)].sum()
        assert lo == pytest.approx(hi)


def test_bad_inputs_are_refused():
    # Q: are negative alpha and mismatched weights refused?
    X = np.ones((3, 2))
    with pytest.raises(ValueError):
        fit_ridge(X, np.ones(3), alpha=-1.0)
    with pytest.raises(ValueError):
        fit_ridge(X, np.ones(3), alpha=1.0, weights=np.ones(2))
