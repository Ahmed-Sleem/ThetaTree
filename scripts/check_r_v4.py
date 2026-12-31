"""Check the v4 usefulness labels for ONE conversation (dataset v4). Read-only unless --write-gz.

Usage:  python3 scripts/check_r_v4.py conv-26                 (final check, all N steps)
        python3 scripts/check_r_v4.py conv-26 --partial       (during work: steps 0..k-1 so far)
        python3 scripts/check_r_v4.py conv-26 --write-gz      (after a PASS: writes the trajectory file)

Files (written by the labelling agent, in datasets/thetatree-locomo-r-v4/labels/):
  <sample>_scores.txt   one line per step t = 0..N-1:   "t<TAB>r_0 r_1 ... r_t"
                        r_i = the score of message i at step t (whole number 0..10), for all i <= t.
  <sample>_changes.csv  columns step,message_index,old_r,new_r,code,note
                        one ARRIVAL row per step (message t, old_r empty) and one row per
                        change: message i < t whose score at step t differs from step t-1.
                        code: one of CODES below. note: at most 10 words (required for OTHER).
  <sample>_recheck.csv  optional: step,message_index,first_r,second_r (10 random steps re-judged).

N comes from datasets/thetatree-locomo-r/messages.csv (v1 file, used only for the count).
Output (--write-gz): datasets/thetatree-locomo-r-v4/trajectories/<sample>_r_by_step.csv.gz
  with columns step,message_index,r_level (one row per pair i <= t), the format scorer code reads.
"""
import csv
import gzip
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V1 = ROOT / "datasets" / "thetatree-locomo-r" / "messages.csv"
BASE = ROOT / "datasets" / "thetatree-locomo-r-v4"
CODES = {
    "ARRIVAL": "score of the message at its own step (no old value)",
    "UP_TOPIC_RETURNS": "an earlier topic comes back (new > old)",
    "UP_NEEDED_BY_NEXT": "the next message needs this message (new > old)",
    "UP_FACT_OR_DECISION": "a fact or decision of this message now matters more (new > old)",
    "DOWN_TOPIC_CLOSED": "the topic is closed or resolved (new < old)",
    "DOWN_SUPERSEDED": "a newer message replaces it (new < old)",
    "DOWN_NOT_NEEDED": "the next message does not use it (new < old)",
    "OTHER": "anything else; note required (any direction)",
}
UP = {"UP_TOPIC_RETURNS", "UP_NEEDED_BY_NEXT", "UP_FACT_OR_DECISION"}
DOWN = {"DOWN_TOPIC_CLOSED", "DOWN_SUPERSEDED", "DOWN_NOT_NEEDED"}


def n_messages(sample, v1=V1):
    with open(v1, newline="", encoding="utf-8") as fh:
        return sum(1 for r in csv.DictReader(fh) if r["sample_id"] == sample)


def check(sample, root=ROOT, partial=False, n=None):
    """Return (errors, stats, rows). rows = list of (step, message_index, r) for pairs i <= t."""
    lab = Path(root) / "datasets" / "thetatree-locomo-r-v4" / "labels"
    errors = []
    if n is None:
        n = n_messages(sample, Path(root) / "datasets" / "thetatree-locomo-r" / "messages.csv")
    scores_path = lab / f"{sample}_scores.txt"
    changes_path = lab / f"{sample}_changes.csv"
    if not scores_path.exists():
        return [f"missing {scores_path.name}"], {}, []
    lines = scores_path.read_text(encoding="utf-8").splitlines()
    lines = [ln for ln in lines if ln.strip()]
    steps_expected = len(lines) if partial else n
    if not partial and len(lines) != n:
        errors.append(f"scores: {len(lines)} lines, expected {n} (one per step 0..{n-1})")
    prev = None
    grid = {}  # (step) -> list of ints
    for k, ln in enumerate(lines):
        if "\t" not in ln:
            errors.append(f"line {k+1}: missing TAB after step")
            break
        s, vals = ln.split("\t", 1)
        try:
            t = int(s)
        except ValueError:
            errors.append(f"line {k+1}: step is not an integer")
            break
        if t != k:
            errors.append(f"line {k+1}: step {t} out of order (expected {k})")
            break
        try:
            v = [int(x) for x in vals.split()]
        except ValueError:
            errors.append(f"step {t}: values must be whole numbers")
            break
        if len(v) != t + 1:
            errors.append(f"step {t}: {len(v)} values, expected {t+1}")
            break
        if any(x < 0 or x > 10 for x in v):
            errors.append(f"step {t}: value outside 0..10")
            break
        grid[t] = v
    rows = []
    for t, v in sorted(grid.items()):
        for i, x in enumerate(v):
            rows.append((t, i, x))
    # changes file
    expected_changes = {}
    for t, v in sorted(grid.items()):
        expected_changes[(t, t)] = (None, v[t], "ARRIVAL")
        if t >= 1 and (t - 1) in grid:
            prevv = grid[t - 1]
            for i in range(t):
                if v[i] != prevv[i]:
                    expected_changes[(t, i)] = (prevv[i], v[i], None)
    seen = {}
    stats = {"up": 0, "down": 0, "same_steps_not_written": 0, "other": 0, "arrival": 0}
    if not changes_path.exists():
        errors.append(f"missing {changes_path.name}")
    else:
        with open(changes_path, newline="", encoding="utf-8") as fh:
            rd = csv.DictReader(fh)
            if rd.fieldnames != ["step", "message_index", "old_r", "new_r", "code", "note"]:
                errors.append("changes.csv: header must be step,message_index,old_r,new_r,code,note")
            for k, r in enumerate(rd, start=2):
                try:
                    t, i = int(r["step"]), int(r["message_index"])
                    new = int(r["new_r"])
                except ValueError:
                    errors.append(f"changes line {k}: step, message_index, new_r must be integers")
                    continue
                code = r["code"]
                if code not in CODES:
                    errors.append(f"changes line {k}: unknown code {code}")
                    continue
                if (t, i) in seen:
                    errors.append(f"changes line {k}: duplicate row for step {t} message {i}")
                seen[(t, i)] = r
                note = (r.get("note") or "").strip()
                if code == "OTHER" and not note:
                    errors.append(f"changes line {k}: OTHER needs a note")
                if len(note.split()) > 10:
                    errors.append(f"changes line {k}: note longer than 10 words")
                if code == "ARRIVAL":
                    if i != t:
                        errors.append(f"changes line {k}: ARRIVAL must be the message of its own step")
                    stats["arrival"] += 1
                    continue
                if i >= t:
                    errors.append(f"changes line {k}: change must be an EARLIER message (index < step)")
                    continue
                old_exp = expected_changes.get((t, i), (None, None, None))
                if (t, i) not in expected_changes or old_exp[2] is not None:
                    errors.append(f"changes line {k}: step {t} message {i} did not change")
                    continue
                if r["old_r"] and int(r["old_r"]) != old_exp[0]:
                    errors.append(f"changes line {k}: old_r {r['old_r']} != scores file {old_exp[0]}")
                if new != old_exp[1]:
                    errors.append(f"changes line {k}: new_r {new} != scores file {old_exp[1]}")
                if code in UP and not new > old_exp[0]:
                    errors.append(f"changes line {k}: code {code} but score did not go up")
                if code in DOWN and not new < old_exp[0]:
                    errors.append(f"changes line {k}: code {code} but score did not go down")
                if code == "OTHER":
                    stats["other"] += 1
                elif code in UP:
                    stats["up"] += 1
                elif code in DOWN:
                    stats["down"] += 1
    for key, (old, new, _) in expected_changes.items():
        if key not in seen:
            errors.append(f"missing changes row: step {key[0]} message {key[1]} ({old} -> {new})")
            if len([e for e in errors if e.startswith("missing changes")]) > 20:
                errors.append("... more missing rows not listed")
                break
    if steps_expected and len(grid) == 0:
        errors.append("no valid steps read")
    return errors, stats, rows


def write_gz(sample, rows, root=ROOT):
    out = Path(root) / "datasets" / "thetatree-locomo-r-v4" / "trajectories"
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{sample}_r_by_step.csv.gz"
    with gzip.open(path, "wt", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["step", "message_index", "r_level"])
        w.writerows(rows)
    return path


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    sample = argv[1]
    partial = "--partial" in argv
    errors, stats, rows = check(sample, partial=partial)
    print(f"{sample}: {'PARTIAL' if partial else 'FINAL'} check. steps read: {len(set(r[0] for r in rows))}")
    print(f"changes: up {stats.get('up', 0)}, down {stats.get('down', 0)}, other {stats.get('other', 0)}, "
          f"arrival rows {stats.get('arrival', 0)}")
    if errors:
        print(f"FAIL: {len(errors)} problem(s)")
        for e in errors[:50]:
            print("  - " + e)
        return 1
    print("PASS")
    if "--write-gz" in argv and not partial:
        print("wrote", write_gz(sample, rows))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
