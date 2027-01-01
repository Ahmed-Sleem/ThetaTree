"""Q: Does the round 9 checker (D67, D68) accept a good file and refuse every kind of bad or formula-made file?

Synthetic conversation of 5 messages, no LoCoMo download needed.
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("check_r_round9", ROOT / "scripts" / "check_r_round9.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)

TEXTS = [
    "Hi there",
    "I adopted a dog named Rex last week",
    "Rex is doing great",
    "ok",
    "What is Rex's name again?",
]
HEADER = C.WHY_HEADER
GOOD_SCORES = ["0 0", "1 0 0", "2 0 8 1", "3 0 9 2 0"]
GOOD_WHY = [
    {"step": "2", "message_index": "1", "score": "8", "future_index": "4", "quote": "What is Rex's name again?"},
    {"step": "3", "message_index": "1", "score": "9", "future_index": "4", "quote": "What is Rex's name again?"},
]


def run(scores=GOOD_SCORES, why=GOOD_WHY, header=HEADER, texts=TEXTS):
    return C.check(scores, why, header, texts)


def test_good_file_passes():
    errors, stats = run()
    assert errors == []
    assert stats["strong_scores"] == 2 and stats["why_rows"] == 2


def test_wrong_number_of_lines_is_refused():
    errors, _ = run(scores=GOOD_SCORES[:-1])
    assert any("expected 4 score lines" in e for e in errors)


def test_wrong_number_of_scores_on_a_line_is_refused():
    errors, _ = run(scores=["0 0", "1 0 0", "2 0 8", "3 0 9 2 0"])
    assert any("step 2: expected 3 scores" in e for e in errors)


def test_score_above_ten_is_refused():
    errors, _ = run(scores=["0 0", "1 0 0", "2 0 8 11", "3 0 9 2 0"])
    assert any("outside 0-10" in e for e in errors)


def test_quote_not_in_future_message_is_refused():
    why = [dict(GOOD_WHY[0], quote="Rex is a cat"), GOOD_WHY[1]]
    errors, _ = run(why=why)
    assert any("not an exact part" in e for e in errors)


def test_quote_longer_than_fifteen_words_is_refused():
    long_text = " ".join(["word"] * 16)
    texts = TEXTS[:4] + [long_text]
    why = [dict(GOOD_WHY[0], quote=long_text), GOOD_WHY[1]]
    errors, _ = run(why=why, texts=texts)
    assert any("longer than 15 words" in e for e in errors)


def test_future_index_outside_window_is_refused():
    why = [dict(GOOD_WHY[0], future_index="1"), GOOD_WHY[1]]
    errors, _ = run(why=why)
    assert any("outside window" in e for e in errors)


def test_missing_why_row_is_refused():
    errors, _ = run(why=[GOOD_WHY[0]])
    assert any("missing why row for step 3, message 1" in e for e in errors)


def test_why_row_for_weak_score_is_refused():
    weak = {"step": "2", "message_index": "1", "score": "1", "future_index": "4", "quote": "Rex"}
    errors, _ = run(why=GOOD_WHY + [weak])
    assert any("below 7" in e or "without a strong score" in e for e in errors)


def test_wrong_header_is_refused():
    errors, _ = run(header=["step", "message_index", "score", "future_index", "text"])
    assert any("header must be" in e for e in errors)


def test_degenerate_all_same_file_is_refused():
    n = 30
    texts = [f"message number {k} with some words" for k in range(n)]
    scores = [f"{t} " + " ".join(["5"] * (t + 1)) for t in range(n - 1)]
    errors, stats = C.check(scores, [], HEADER, texts)
    assert any("degenerate" in e for e in errors)
    assert any("copy guard" in e for e in errors)


def test_copied_previous_line_is_refused():
    # every step repeats the previous step's values (copy) with different values on the new message
    n = 30
    texts = [f"message number {k} with some words" for k in range(n)]
    scores = []
    for t in range(n - 1):
        prev = [(i * 3) % 10 for i in range(t + 1)]
        scores.append(f"{t} " + " ".join(str(v) for v in prev))
    errors, stats = C.check(scores, [], HEADER, texts)
    assert stats["copy_share"] > 0.9
    assert any("copy guard" in e for e in errors)
