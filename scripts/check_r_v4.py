"""Check the v4 dependency labels for ONE conversation (dataset v4, sparse, round 8, D64).

Read-only unless --write-gz. Needs the LoCoMo text (bash scripts/fetch_datasets.sh locomo).

Usage:
  python3 scripts/check_r_v4.py conv-26                  final check, must print PASS
  python3 scripts/check_r_v4.py conv-26 --partial        during work: rows so far
  python3 scripts/check_r_v4.py conv-26 --write-gz       after PASS: writes the trajectory

Meaning (D64): a row says "at step t, the next message t+1 depends on message i, with
score s (1 to 10)". Every (t, i) with NO row has score 0. No carry-forward.

Files in datasets/thetatree-locomo-r-v4/labels/:
  <sample>_refs.csv      header exactly: step,message_index,score,quote_next,quote_old,code,note
                         quote_next: exact text copied from message step+1
                         quote_old:  exact text copied from message message_index
  <sample>_recheck.csv   header exactly: step,message_index,first_score,second_score
                         10 random steps re-judged blind; one row per (step, i) that either
                         answer scores. Missing = 0.

Output (--write-gz): datasets/thetatree-locomo-r-v4/trajectories/<sample>_r_by_step.csv.gz
  columns step,message_index,r_level, one row per pair i <= t, 0 where there is no row.
"""
import csv
import gzip
import os
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

REFS_HEADER = ["step", "message_index", "score", "quote_next", "quote_old", "code", "note"]
RECHECK_HEADER = ["step", "message_index", "first_score", "second_score"]
CODES = {
    "REFERS_BACK": "the next message refers explicitly to message i",
    "NAMES_FACT": "the next message uses a name, fact, number or decision from message i",
    "ANSWERS": "the next message answers a question or plan from message i",
    "CONTINUES": "the next message continues the topic of message i",
    "OTHER": "anything else; note required",
}
MAX_NOTE_WORDS = 12
MIN_ROWS_FOR_SHAPE_CHECKS = 20
MAX_SHARE_ONE_SCORE = 0.60     # no single score may be more than 60% of the rows
MAX_SAME_NOTE = 5              # one note text at most 5 times
MAX_SAME_QUOTE_PAIR = 2        # one (quote_next, quote_old) pair at most 2 times
MIN_RECHECK_AGREEMENT = 0.80
MIN_RECHECK_STEPS = 10


def norm(s):
    return " ".join(s.split())


def load_messages(sample, locomo_path):
    from thetatree.locomo import load_locomo_text
    data = load_locomo_text(str(locomo_path))
    if sample not in data:
        raise SystemExit(f"{sample} not in {locomo_path}")
    return [norm(m["text"]) for m in data[sample]["messages"]]


def n_messages(sample, v1):
    with open(v1, newline="", encoding="utf-8") as fh:
        return sum(1 for r in csv.DictReader(fh) if r["sample_id"] == sample)


def check(sample, root=ROOT, partial=False, locomo_path=None, messages=None):
    """Return (errors, stats, rows). rows = {(step, i): (score, code, quote_next, quote_old)}."""
    root = Path(root)
    errors = []
    base = root / "datasets" / "thetatree-locomo-r-v4" / "labels"
    refs_path = base / f"{sample}_refs.csv"
    rc_path = base / f"{sample}_recheck.csv"
    if locomo_path is None:
        locomo_path = ROOT / "data" / "locomo" / "data" / "locomo10.json"
    if messages is None:
        messages = load_messages(sample, locomo_path)
    n = len(messages)
    expected_n = n_messages(sample, root / "datasets" / "thetatree-locomo-r" / "messages.csv")
    if n != expected_n:
        errors.append(f"LoCoMo has {n} messages for {sample}, messages.csv has {expected_n}")
    if not refs_path.exists():
        return [f"missing {refs_path.name}"], {}, {}

    rows = {}
    raw = []
    with open(refs_path, newline="", encoding="utf-8") as fh:
        rd = csv.DictReader(fh)
        if rd.fieldnames != REFS_HEADER:
            errors.append("refs.csv: header must be " + ",".join(REFS_HEADER))
            return errors, {}, {}
        for k, r in enumerate(rd, start=2):
            try:
                t, i, s = int(r["step"]), int(r["message_index"]), int(r["score"])
            except ValueError:
                errors.append(f"line {k}: step, message_index, score must be whole numbers")
                continue
            raw.append((k, t, i, s, r))
            if not (0 <= t <= n - 2):
                errors.append(f"line {k}: step {t} outside 0..{n-2} (the last message has no next message)")
                continue
            if not (0 <= i <= t):
                errors.append(f"line {k}: message_index {i} must be between 0 and step {t}")
                continue
            if not (1 <= s <= 10):
                errors.append(f"line {k}: score {s} must be 1..10 (no row means 0)")
                continue
            if (t, i) in rows:
                errors.append(f"line {k}: duplicate row for step {t} message {i}")
                continue
            code = r["code"]
            if code not in CODES:
                errors.append(f"line {k}: code {code!r} not in {sorted(CODES)}")
                continue
            note = r["note"]
            if code == "OTHER" and not note.strip():
                errors.append(f"line {k}: OTHER needs a note")
            if note and len(note.split()) > MAX_NOTE_WORDS:
                errors.append(f"line {k}: note longer than {MAX_NOTE_WORDS} words")
            if "," in note:
                errors.append(f"line {k}: no commas in the note (use a semicolon)")
            qn, qo = norm(r["quote_next"]), norm(r["quote_old"])
            if not qn or not qo:
                errors.append(f"line {k}: both quotes are required")
                continue
            if qn not in messages[t + 1]:
                errors.append(f"line {k}: quote_next is not an exact part of message {t+1}")
                continue
            if qo not in messages[i]:
                errors.append(f"line {k}: quote_old is not an exact part of message {i}")
                continue
            rows[(t, i)] = (s, code, qn, qo, note)

    stats = {"steps": n - 1, "rows": len(rows)}
    if rows:
        scores = Counter(v[0] for v in rows.values())
        top_share = max(scores.values()) / len(rows)
        offsets = Counter(t - i for (t, i) in rows)
        stats.update({
            "steps_with_refs": len({t for (t, _) in rows}),
            "score_hist": {k: scores.get(k, 0) for k in range(1, 11)},
            "codes": dict(Counter(v[1] for v in rows.values())),
            "offsets_distinct": len(offsets),
            "top_score_share": round(top_share, 3),
        })
        if len(rows) >= MIN_ROWS_FOR_SHAPE_CHECKS:
            if top_share > MAX_SHARE_ONE_SCORE:
                errors.append(f"spread: one score is {top_share:.0%} of rows (limit {MAX_SHARE_ONE_SCORE:.0%})")
            if len(offsets) <= 2:
                errors.append(f"formula: all refs sit at only {len(offsets)} distance(s) from the step")
            notes = Counter(v[4] for v in rows.values() if v[4])
            if notes and notes.most_common(1)[0][1] > MAX_SAME_NOTE:
                errors.append(f"notes: one note text is used {notes.most_common(1)[0][1]} times")
            pairs = Counter((v[2], v[3]) for v in rows.values())
            if pairs.most_common(1)[0][1] > MAX_SAME_QUOTE_PAIR:
                errors.append("quotes: one quote pair is used more than "
                              f"{MAX_SAME_QUOTE_PAIR} times")
    else:
        stats.update({"steps_with_refs": 0, "codes": {}, "score_hist": {}})

    if not partial:
        if not rc_path.exists():
            errors.append(f"missing {rc_path.name} (10 blind re-judged steps)")
        else:
            errors += check_recheck(rc_path, rows, stats)
    return errors, stats, {k: (v[0]) for k, v in rows.items()}


def check_recheck(path, rows, stats):
    errors = []
    with open(path, newline="", encoding="utf-8") as fh:
        rd = csv.DictReader(fh)
        if rd.fieldnames != RECHECK_HEADER:
            return ["recheck.csv: header must be " + ",".join(RECHECK_HEADER)]
        items = list(rd)
    steps = {int(r["step"]) for r in items}
    if len(steps) < MIN_RECHECK_STEPS:
        errors.append(f"recheck: only {len(steps)} steps, need {MIN_RECHECK_STEPS}")
    agree = total = 0
    for r in items:
        try:
            t, i = int(r["step"]), int(r["message_index"])
            a, b = int(r["first_score"]), int(r["second_score"])
        except ValueError:
            errors.append("recheck: values must be whole numbers")
            continue
        ref = rows[(t, i)][0] if (t, i) in rows else 0
        if a != ref:
            errors.append(f"recheck: first_score for step {t} message {i} is {a}, refs.csv says {ref}")
        total += 1
        agree += (a == b)
    if total:
        rate = agree / total
        stats["recheck_agreement"] = round(rate, 3)
        if rate < MIN_RECHECK_AGREEMENT:
            errors.append(f"recheck: agreement {rate:.0%} is below {MIN_RECHECK_AGREEMENT:.0%}")
    return errors


def write_gz(sample, root, rows, n):
    out_dir = Path(root) / "datasets" / "thetatree-locomo-r-v4" / "trajectories"
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{sample}_r_by_step.csv.gz"
    with gzip.open(path, "wt", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["step", "message_index", "r_level"])
        for t in range(n):
            for i in range(t + 1):
                w.writerow([t, i, rows.get((t, i), 0)])
    return path


def main(argv):
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    sample = argv[0]
    partial = "--partial" in argv
    errors, stats, rows = check(sample, partial=partial)
    print(f"{sample}: {'PARTIAL' if partial else 'FINAL'} check. stats: {stats}")
    for e in errors[:60]:
        print("  ERROR:", e)
    if len(errors) > 60:
        print(f"  ... {len(errors) - 60} more errors")
    if errors:
        print("FAIL")
        return 1
    if "--write-gz" in argv:
        if partial:
            print("--write-gz needs a final check, not --partial")
            return 1
        messages = load_messages(sample, ROOT / "data" / "locomo" / "data" / "locomo10.json")
        path = write_gz(sample, ROOT, rows, len(messages))
        print(f"wrote {path}")
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
