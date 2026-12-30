"""Q: Does the loader refuse a label row that does not match the LoCoMo text? (no data needed)"""
import pytest
from thetatree.locomo import align_messages


def test_mismatched_dia_id_is_refused():
    # Q: a label row with a different dia_id must stop the run, not pass silently.
    text = {"s": {"messages": [{"dia_id": "D1:1", "text": "hi"}], "qa": []}}
    rows = [{"sample_id": "s", "msg_index": "0", "dia_id": "D1:2"}]
    with pytest.raises(ValueError):
        align_messages(text, rows)


def test_count_mismatch_is_refused():
    # Q: a conversation with more label rows than LoCoMo messages must stop the run.
    text = {"s": {"messages": [{"dia_id": "D1:1", "text": "hi"}], "qa": []}}
    rows = [{"sample_id": "s", "msg_index": "0", "dia_id": "D1:1"},
            {"sample_id": "s", "msg_index": "1", "dia_id": "D1:2"}]
    with pytest.raises(ValueError):
        align_messages(text, rows)


def test_matching_rows_return_texts_in_index_order():
    # Q: are texts returned in msg_index order, even if the rows arrive shuffled?
    text = {"s": {"messages": [{"dia_id": "D1:1", "text": "first"},
                               {"dia_id": "D1:2", "text": "second"}], "qa": []}}
    rows = [{"sample_id": "s", "msg_index": "1", "dia_id": "D1:2"},
            {"sample_id": "s", "msg_index": "0", "dia_id": "D1:1"}]
    assert align_messages(text, rows) == {"s": ["first", "second"]}
