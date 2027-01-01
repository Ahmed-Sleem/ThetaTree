"""Q: Does the v4 checker (D64, sparse dependency labels) accept a good file and refuse every kind of bad or formula-made file?

Synthetic conversation, no LoCoMo download needed. The checker gets the message list directly.
"""
import csv
import gzip
import importlib.util
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("check_r_v4", ROOT / "scripts" / "check_r_v4.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)

SAMPLE = "conv-t"
N = 40


def messages():
    return [f"message {k} about topic {k % 7} with word w{k} and more text" for k in range(N)]


def quote(text):
    return " ".join(text.split()[:4])          # "message k about topic"


def make_root(tmp_path):
    root = tmp_path
    (root / "datasets" / "thetatree-locomo-r").mkdir(parents=True)
    with open(root / "datasets" / "thetatree-locomo-r" / "messages.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["sample_id", "msg_index"])
        for k in range(N):
            w.writerow([SAMPLE, k])
    (root / "datasets" / "thetatree-locomo-r-v4" / "labels").mkdir(parents=True)
    return root


def good_rows():
    """Varied distances, all scores 1..10 in rotation, unique notes. Valid by construction."""
    msgs = messages()
    rows = []
    k = 0
    for t in range(5, N - 1):
        for i in sorted({0, t // 2, t - 3, t - 1, t} & set(range(t + 1)))[:3]:
            s = (k % 10) + 1
            k += 1
            rows.append({
                "step": t, "message_index": i, "score": s,
                "quote_next": quote(msgs[t + 1]), "quote_old": quote(msgs[i]),
                "code": ["REFERS_BACK", "NAMES_FACT", "ANSWERS", "CONTINUES"][k % 4],
                "note": f"t+1 uses item {i} of step {t}",
            })
    return rows


def write_refs(root, rows):
    p = root / "datasets" / "thetatree-locomo-r-v4" / "labels" / f"{SAMPLE}_refs.csv"
    with open(p, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=C.REFS_HEADER)
        w.writeheader()
        for r in rows:
            w.writerow(r)


def write_recheck(root, rows, steps=range(5, 15), flip=False):
    by_key = {(r["step"], r["message_index"]): r["score"] for r in rows}
    p = root / "datasets" / "thetatree-locomo-r-v4" / "labels" / f"{SAMPLE}_recheck.csv"
    with open(p, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(C.RECHECK_HEADER)
        for (t, i), s in sorted(by_key.items()):
            if t in steps:
                w.writerow([t, i, s, (s % 10) + 1 if flip else s])


def run(root, rows, **kw):
    write_refs(root, rows)
    errors, stats, _ = C.check(SAMPLE, root=root, messages=messages(), **kw)
    return errors, stats


def test_valid_file_passes(tmp_path):
    root = make_root(tmp_path)
    rows = good_rows()
    write_recheck(root, rows)
    errors, stats = run(root, rows)
    assert errors == []
    assert stats["rows"] == len(rows)


def test_quote_next_must_be_exact_text_of_next_message(tmp_path):
    root = make_root(tmp_path)
    rows = good_rows()
    rows[3]["quote_next"] = "this sentence is invented"
    write_recheck(root, good_rows())
    errors, _ = run(root, rows)
    assert any("quote_next" in e for e in errors)


def test_quote_old_must_be_exact_text_of_cited_message(tmp_path):
    root = make_root(tmp_path)
    rows = good_rows()
    rows[5]["quote_old"] = "message 999 about nothing"
    write_recheck(root, good_rows())
    errors, _ = run(root, rows)
    assert any("quote_old" in e for e in errors)


def test_cannot_cite_a_message_after_the_step(tmp_path):
    root = make_root(tmp_path)
    rows = good_rows()
    rows[2]["message_index"] = rows[2]["step"] + 1
    write_recheck(root, good_rows())
    errors, _ = run(root, rows)
    assert any("message_index" in e and "between 0 and step" in e for e in errors)


def test_score_zero_is_not_written(tmp_path):
    root = make_root(tmp_path)
    rows = good_rows()
    rows[0]["score"] = 0
    write_recheck(root, good_rows())
    errors, _ = run(root, rows)
    assert any("score 0" in e for e in errors)


def test_formula_pattern_is_refused(tmp_path):
    """Only the two cells next to the step (the old formula) must fail."""
    root = make_root(tmp_path)
    msgs = messages()
    rows = []
    for t in range(5, N - 1):
        for i, s in ((t - 1, 7), (t, 10)):
            rows.append({"step": t, "message_index": i, "score": s,
                         "quote_next": quote(msgs[t + 1]), "quote_old": quote(msgs[i]),
                         "code": "CONTINUES", "note": f"t+1 continues {i}"})
    write_recheck(root, rows)
    errors, _ = run(root, rows)
    assert any("formula" in e for e in errors)


def test_spread_one_score_dominating_is_refused(tmp_path):
    root = make_root(tmp_path)
    rows = good_rows()
    for r in rows:
        r["score"] = 1
    write_recheck(root, rows)
    errors, _ = run(root, rows)
    assert any("spread" in e for e in errors)


def test_other_needs_a_note(tmp_path):
    root = make_root(tmp_path)
    rows = good_rows()
    rows[4]["code"] = "OTHER"
    rows[4]["note"] = ""
    write_recheck(root, good_rows())
    errors, _ = run(root, rows)
    assert any("OTHER needs a note" in e for e in errors)


def test_note_limits(tmp_path):
    root = make_root(tmp_path)
    rows = good_rows()
    rows[1]["note"] = "one two three four five six seven eight nine ten eleven twelve thirteen"
    rows[6]["note"] = "has, a comma"
    write_recheck(root, good_rows())
    errors, _ = run(root, rows)
    assert any("longer than" in e for e in errors)
    assert any("no commas" in e for e in errors)


def test_recheck_must_match_first_answer(tmp_path):
    root = make_root(tmp_path)
    rows = good_rows()
    write_recheck(root, rows)
    p = root / "datasets" / "thetatree-locomo-r-v4" / "labels" / f"{SAMPLE}_recheck.csv"
    text = p.read_text(encoding="utf-8").splitlines()
    parts = text[1].split(",")
    parts[2] = str((int(parts[2]) % 10) + 1)          # first_score no longer equals refs.csv
    text[1] = ",".join(parts)
    p.write_text("\n".join(text) + "\n", encoding="utf-8")
    errors, _ = run(root, rows)
    assert any("first_score" in e for e in errors)


def test_recheck_agreement_below_limit_is_refused(tmp_path):
    root = make_root(tmp_path)
    rows = good_rows()
    write_recheck(root, rows, flip=True)              # every second answer differs
    errors, _ = run(root, rows)
    assert any("agreement" in e for e in errors)


def test_final_needs_recheck_partial_does_not(tmp_path):
    root = make_root(tmp_path)
    rows = good_rows()
    errors, _ = run(root, rows)
    assert any("missing" in e and "recheck" in e for e in errors)
    errors, _ = run(root, rows, partial=True)
    assert errors == []


def test_write_gz_is_dense_with_zeros(tmp_path):
    root = make_root(tmp_path)
    rows = good_rows()
    write_refs(root, rows)
    write_recheck(root, rows)
    errors, _, grid = C.check(SAMPLE, root=root, messages=messages())
    assert errors == []
    path = C.write_gz(SAMPLE, root, grid, N)
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        got = list(csv.reader(fh))
    assert got[0] == ["step", "message_index", "r_level"]
    assert len(got) - 1 == N * (N + 1) // 2           # one row per pair i <= t
    values = {(int(a), int(b)): int(c) for a, b, c in got[1:]}
    assert values[(N - 1, 0)] == 0                    # last step has no next message: all zero
    for r in rows:
        assert values[(r["step"], r["message_index"])] == r["score"]
