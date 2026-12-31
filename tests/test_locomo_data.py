"""Q: Does the LoCoMo text align with the ThetaTree label tables, and are the folds right?

Needs data/locomo (fetched by scripts/fetch_datasets.sh locomo). Skipped if absent.
"""
import os
import pytest
from thetatree.locomo import (FOLDS, load_locomo_text, load_tables, align_messages,
                              answerable_probes, probe_counts)

ROOT = os.path.join(os.path.dirname(__file__), "..")
LOCOMO = os.path.join(ROOT, "data", "locomo", "data", "locomo10.json")
DATASET = os.path.join(ROOT, "datasets", "thetatree-locomo-r-v2")
needs_data = pytest.mark.skipif(not os.path.exists(LOCOMO), reason="LoCoMo not fetched")


def test_folds_cover_ten_conversations_once():
    # Q: do the five fixed pairs cover all ten conversations, each exactly once?
    ids = [c for _, pair in FOLDS for c in pair]
    assert len(ids) == 10 and len(set(ids)) == 10


@needs_data
def test_every_message_aligns_by_dia_id():
    # Q: do all 5,882 label rows match a LoCoMo message with the same dia_id and position?
    text = load_locomo_text(LOCOMO)
    msg_rows, _, _ = load_tables(DATASET)
    texts = align_messages(text, msg_rows)
    assert sum(len(v) for v in texts.values()) == 5882


@needs_data
def test_answerable_probes_and_their_evidence():
    # Q: are there 1,535 answerable probes, and does each evidence ID exist in its conversation?
    text = load_locomo_text(LOCOMO)
    _, probe_rows, _ = load_tables(DATASET)
    ap = answerable_probes(probe_rows)
    assert len(ap) == 1535 == probe_counts(probe_rows)["answerable"]
    dia = {sid: {m["dia_id"] for m in text[sid]["messages"]} for sid in text}
    assert all(e in dia[p["sample_id"]] for p in ap for e in p["evidence"])


@needs_data
def test_arrays_for_m3_have_the_right_shapes_and_ranges():
    # Q: does every conversation have aligned arrays (vectors, sessions, label in [0,1], ages >= 0)?
    from thetatree.embed import hashing
    from thetatree.evaluate import build_context
    ctx = build_context(LOCOMO, DATASET, hashing(64))
    assert len(ctx["arr"]) == 10
    total = 0
    for sid, a in ctx["arr"].items():
        n = len(a["a2"])
        total += n
        assert a["V"].shape == (n, 64) and len(a["sess"]) == n == len(a["age"]) == len(a["words"])
        assert ((a["a2"] >= 0) & (a["a2"] <= 1)).all()
        assert min(a["age"]) >= 0
        assert a["sess"] == sorted(a["sess"])
    assert total == 5882
