"""Q: Do the protocol helpers, controls, and v4 metrics compute what the spec says? (numpy only)"""
import numpy as np
import pytest

from thetatree import dyn_metrics as M
from thetatree import dyn_protocol as P
from thetatree.metrics import spearman


def test_bins_are_0_3_4_6_7_8_9_10():
    assert list(P.target_bin([0, 3, 4, 6, 7, 8, 9, 10])) == [0, 0, 1, 1, 2, 2, 3, 3]


def test_lower_mask_is_causal_pairs_only():
    m = P.lower_mask(4)
    assert m[2, 2] and m[2, 0] and not m[2, 3]


def test_recency_control_formula():
    r = P.recency_control(4)
    assert r[3, 3] == pytest.approx(10.0)          # newest message at t=3
    assert r[3, 0] == pytest.approx(2.5)           # 10*(0+1)/(3+1)


def test_length_control_is_percentile_of_seen_messages_only():
    w = np.array([5.0, 50.0, 5.0, 200.0])
    r = P.length_control(w)
    assert r[3, 3] == pytest.approx(10.0)          # longest among 0..3
    assert r[2, 2] == pytest.approx(2.5)           # ties count half, uses messages 0..2 only
    assert np.isnan(r[1, 2])                       # above the diagonal stays empty


def test_age_bucket_is_causal_and_zero_above_diagonal():
    a = P.age_matrix(3)
    assert a[2, 0] == P.age_bucket(2) and a[1, 1] == 0 and a[0, 2] == 0
    assert P.age_bucket(0) == 0 and P.age_bucket(1) == 1 and P.age_bucket(4) == 3
    assert int(P.age_bucket(10_000)) == P.N_AGE_BUCKETS - 1


def test_avg_rank_and_spearman_match_existing_implementation():
    rng = np.random.default_rng(1)
    x = rng.integers(0, 5, 300).astype(float)
    y = x + rng.normal(size=300)
    assert M.spearman_np(x, y) == pytest.approx(spearman(list(x), list(y)), abs=1e-9)


def test_auc_and_ap_on_known_cases():
    assert M.auc(np.array([1, 1, 0, 0]), np.array([0.9, 0.6, 0.5, 0.1])) == pytest.approx(1.0)
    assert M.auc(np.array([1, 0]), np.array([0.2, 0.8])) == pytest.approx(0.0)
    assert M.average_precision(np.array([1, 0, 1, 0]), np.array([0.9, 0.8, 0.7, 0.1])) == pytest.approx(
        (1 / 1 + 2 / 3) / 2)


def test_summarise_reports_every_spec_metric_and_majority_baseline():
    rng = np.random.default_rng(2)
    y = rng.integers(0, 11, 500).astype(float)
    p = np.clip(y + rng.normal(scale=1.0, size=500), 0, 10)
    s = M.summarise(p, y, rng.normal(size=500))
    for key in ["spearman", "pearson", "mae", "rmse", "accuracy_exact", "accuracy_within1",
                "majority_bin_accuracy", "balanced_accuracy_bins", "bias_by_bin",
                "auc_high_r", "ap_high_r", "ap_high_r_chance", "balanced_accuracy_by_bin",
                "partial_spearman_given_length", "spearman_length_vs_target"]:
        assert key in s
    assert s["accuracy_within1"] >= s["accuracy_exact"]
    assert set(s["bias_by_bin"]) == {"0-3", "4-6", "7-8", "9-10"}


def test_flatten_pairs_uses_only_i_le_t():
    n = 3
    Y = np.full((n, n), np.nan)
    Y[np.tril_indices(n)] = 1.0
    p, y, _ = M.flatten_pairs({"s": Y}, {"s": Y})
    assert len(p) == n * (n + 1) // 2
