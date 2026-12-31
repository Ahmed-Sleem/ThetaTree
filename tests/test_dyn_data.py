"""Q: Does the v3 loader accept exactly the carry-forward trajectories and refuse anything malformed?"""
import numpy as np
import pytest

import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import _dyn_fixture as F  # noqa: E402
from thetatree import dyn_data as D  # noqa: E402


def test_split_matches_the_approved_split(tmp_path):
    F.build(str(tmp_path))
    s = D.read_split(str(tmp_path / D.SPLIT_CSV))
    assert s == F.SPLIT


def test_trajectory_loads_as_lower_triangle(tmp_path):
    F.build(str(tmp_path), n_msgs=(6,) * 10)
    n, R = D.load_trajectory("conv-26", root=str(tmp_path))
    assert n == 6
    assert not np.isnan(R[np.tril_indices(n)]).any()
    assert np.isnan(R[0, 1])


def test_wrong_row_count_is_refused(tmp_path):
    F.build(str(tmp_path), n_msgs=(6,) * 10)
    import gzip
    path = tmp_path / D.NEW_LABEL_DIR / "trajectories" / "conv-26_r_by_step.csv.gz"
    with gzip.open(path, "rt") as fh:
        lines = fh.read().splitlines()
    with gzip.open(path, "wt") as fh:
        fh.write("\n".join(lines[:-1]) + "\n")
    with pytest.raises(ValueError):
        D.load_trajectory("conv-26", root=str(tmp_path))


def test_value_outside_0_10_is_refused(tmp_path):
    F.build(str(tmp_path), n_msgs=(4,) * 10)
    import gzip
    path = tmp_path / D.NEW_LABEL_DIR / "trajectories" / "conv-26_r_by_step.csv.gz"
    with gzip.open(path, "rt") as fh:
        lines = fh.read().splitlines()
    lines[1] = "0,0,11"
    with gzip.open(path, "wt") as fh:
        fh.write("\n".join(lines) + "\n")
    with pytest.raises(ValueError):
        D.load_trajectory("conv-26", root=str(tmp_path))


def test_message_order_must_match_v1(tmp_path):
    F.build(str(tmp_path), n_msgs=(4,) * 10)
    with pytest.raises(ValueError):
        D.check_dia_ids("conv-26", ["D1:2", "D1:1", "D1:3", "D1:4"], root=str(tmp_path))
    assert D.check_dia_ids("conv-26", ["D1:1", "D1:2", "D1:3", "D1:4"], root=str(tmp_path)) == 4


def test_fold_pairs_cover_the_ten_conversations_once():
    flat = [s for _, pair in D.FOLD_PAIRS for s in pair]
    assert len(flat) == 10 and len(set(flat)) == 10
