"""Scorer tests: they call the package (thetatree.scorer, thetatree.encoder), not re-implement it.
Torch tests are skipped when torch is not installed."""
import numpy as np
import pytest

from thetatree import encoder, scorer


def test_mean_pool_ignores_padding():
    tv = np.array([[[1.0, 1.0], [3.0, 3.0], [9.0, 9.0]]])
    mask = np.array([[1, 1, 0]])
    assert np.allclose(encoder.mean_pool(tv, mask), [[2.0, 2.0]])


def test_log_length_is_monotone_and_scaled():
    x = scorer.log_length([1, 5, 50])
    assert np.all(np.diff(x) > 0)
    assert np.isclose(x[0], np.log(2) / 5)


def test_class_weights_balance_positives_and_negatives():
    ev = np.array([0, 0, 0, 1])
    w = scorer.class_weights(ev)
    assert np.allclose(w, [1, 1, 1, 3])
    # total weight of positives equals total weight of negatives (3 vs 3)
    assert np.isclose(w[ev == 1].sum(), w[ev == 0].sum())


def test_causal_percentile_ignores_future():
    conv = np.array(["a", "a", "a", "b"])
    order = np.array([0, 1, 2, 0])
    s1 = np.array([0.1, 0.5, 0.9, 0.3])
    s2 = np.array([0.1, 0.5, 0.0, 0.3])  # only the LAST message of conv a changed
    p1 = scorer.causal_percentile(s1, conv, order)
    p2 = scorer.causal_percentile(s2, conv, order)
    assert np.allclose(p1[:2], p2[:2])          # earlier messages unchanged
    assert p1[2] == 1.0 and p2[2] == pytest.approx(1 / 3)


def test_causal_percentile_respects_message_order():
    conv = np.array(["a", "a", "a"])
    order = np.array([2, 0, 1])                 # positions in the conversation
    s = np.array([0.05, 0.1, 0.5])              # time order is message 1 (0.1), 2 (0.5), 0 (0.05)
    p = scorer.causal_percentile(s, conv, order)
    assert p[1] == 1.0                          # first in time: nothing earlier, so it is the max so far
    assert p[2] == 1.0                          # 0.5 is above 0.1
    assert p[0] == pytest.approx(1 / 3)         # 0.05 is the smallest of the three, but comes last


def test_auc_and_average_precision_known_values():
    y = np.array([0, 0, 1, 1])
    assert scorer.auc(y, [0.1, 0.2, 0.8, 0.9]) == 1.0
    assert scorer.auc(y, [0.9, 0.8, 0.2, 0.1]) == 0.0
    assert scorer.auc(y, [0.5, 0.5, 0.5, 0.5]) == 0.5
    assert scorer.average_precision(y, [0.1, 0.2, 0.8, 0.9]) == 1.0
    assert scorer.average_precision([1, 0, 0, 0], [0.1, 0.2, 0.3, 0.4]) == pytest.approx(0.25)


def test_cut_metrics_perfect_and_majority():
    y = np.array([0, 0, 0, 1])
    m = scorer.cut_metrics(y, [0.1, 0.2, 0.3, 0.9])
    assert m["accuracy_at_cut"] == 1.0 and m["majority_accuracy"] == 0.75
    assert m["recall_at_cut"] == 1.0


def test_ridge_recovers_linear_signal():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(200, 3))
    y = X @ np.array([1.0, -2.0, 0.5]) + 3.0
    pred = scorer.ridge_fit_predict(X, y, X, alpha=1e-6)
    assert np.allclose(pred, y, atol=1e-3)


def test_paired_cluster_bootstrap_identical_arms_have_zero_difference():
    groups = np.array(["a"] * 5 + ["b"] * 5 + ["c"] * 5)
    vals = np.arange(15, dtype=float)
    point, lo, hi = scorer.paired_cluster_bootstrap(lambda idx: float(np.mean(vals[idx]) - np.mean(vals[idx])),
                                                    groups, B=50, seed=1)
    assert point == 0.0 and lo == 0.0 and hi == 0.0


def test_score_metrics_keys_and_perfect_ranking():
    n = 40
    rng = np.random.default_rng(1)
    A2 = rng.uniform(size=n)
    ev = (A2 > 0.5).astype(int)
    lw = rng.uniform(size=n)
    m = scorer.score_metrics(A2, A2, rng.uniform(size=n), lw, ev)
    assert m["rho_A2"] == pytest.approx(1.0)
    assert m["auc_cited"] == 1.0
    for k in ["rho_B2", "partial_A2_given_len", "ap_cited", "accuracy_at_cut", "majority_accuracy"]:
        assert k in m


torch = pytest.importorskip("torch")


def test_fit_mlp_learns_and_early_stops():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(400, 8))
    y = (X[:, 0] > 0).astype(float) * 0.8 + 0.05
    w = np.ones(400)
    model, info = scorer.fit_mlp(X[:300], y[:300], w[:300], dev=(X[300:], y[300:], w[300:]),
                                 hidden=16, lr=1e-2, max_epochs=60, patience=6, seed=0)
    pred = scorer.predict_mlp(model, X[300:])
    assert scorer.auc((y[300:] > 0.3).astype(int), pred) > 0.9
    assert 0 <= info["best_epoch"] < info["epochs_run"]


def test_weighted_loss_counts_positives_more():
    pred = torch.tensor([0.0, 0.0])
    y = torch.tensor([1.0, 0.0])
    unweighted = scorer._mlp_loss(pred, y, torch.tensor([1.0, 1.0]), "wmse")
    weighted = scorer._mlp_loss(pred, y, torch.tensor([3.0, 1.0]), "wmse")
    assert float(weighted) > float(unweighted) * 0.99 and float(weighted) != float(unweighted)


def test_causal_gru_output_ignores_future_inputs():
    torch.manual_seed(0)
    model = scorer.build_gru(4, hidden=8)
    model.eval()
    x = np.random.default_rng(0).normal(size=(10, 4))
    x2 = x.copy()
    x2[7:] += 5.0                               # change only messages 7..9
    a = scorer.predict_gru(model, x)
    b = scorer.predict_gru(model, x2)
    assert np.allclose(a[:7], b[:7], atol=1e-6)
    assert not np.allclose(a[7:], b[7:])


def test_fit_gru_runs_on_two_conversations():
    rng = np.random.default_rng(0)
    seqs = [{"X": rng.normal(size=(30, 5)), "y": rng.uniform(size=30), "w": np.ones(30)} for _ in range(2)]
    model, info = scorer.fit_gru(seqs, dev_seqs=seqs[:1], hidden=8, max_epochs=3, patience=2, seed=0)
    assert len(info["dev_curve"]) >= 1
    assert scorer.predict_gru(model, seqs[0]["X"]).shape == (30,)
