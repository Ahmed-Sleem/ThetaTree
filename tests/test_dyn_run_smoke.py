"""Q: Does the whole v4 pipeline run offline on a tiny fixture (hashing embedder, no torch download)?"""
import json
import os
import sys

import pytest

pytest.importorskip("torch")
sys.path.insert(0, os.path.dirname(__file__))
import _dyn_fixture as F  # noqa: E402
from thetatree import dyn_run  # noqa: E402


def test_holdout_smoke(tmp_path):
    F.build(str(tmp_path))
    out = tmp_path / "holdout.json"
    dyn_run.main(["--root", str(tmp_path), "--locomo", str(tmp_path / "data/locomo/data/locomo10.json"),
                  "--mode", "holdout", "--embedder", "hashing", "--seeds", "1", "--max-epochs", "2",
                  "--out", str(out)])
    r = json.loads(out.read_text())
    assert r["mode"] == "holdout" and len(r["folds"]) == 1
    assert "pooled_model" in r and "pass_rule_checks" in r
    assert r["limit"].startswith("Agreement")


def test_cv_smoke_has_five_folds_and_controls(tmp_path):
    F.build(str(tmp_path))
    out = tmp_path / "cv.json"
    dyn_run.main(["--root", str(tmp_path), "--locomo", str(tmp_path / "data/locomo/data/locomo10.json"),
                  "--mode", "cv", "--embedder", "hashing", "--seeds", "1", "--max-epochs", "2",
                  "--out", str(out)])
    r = json.loads(out.read_text())
    assert len(r["folds"]) == 5
    assert {f["chosen_arch"] for f in r["folds"]} <= {"gru", "mamba"}
    for f in r["folds"]:
        assert set(f["controls"]) == {"control_recency", "control_length", "control_constant"}
    assert r["best_control"] in {"control_recency", "control_length", "control_constant"}
