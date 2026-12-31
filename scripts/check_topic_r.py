"""Check the dynamic r labels for ONE conversation (dataset v3, change-log format, scale 0-10). Read-only.

Usage:  python scripts/check_topic_r.py conv-26             (final: all N steps)
        python scripts/check_topic_r.py conv-26 --partial    (during work: steps 0..k-1 so far)

Files (written by the labelling agent, in datasets/thetatree-locomo-r-v3/labels/):
  <sample>_new_r.csv    columns: step,dia_id,r_level,topic,reason,notes
                        one row per step: r_level of the message WHEN IT ARRIVES (0-10)
  <sample>_updates.csv  columns: step,changed_index,new_r_level,reason
                        any number of rows per step: at step t, the earlier message changed_index
                        gets new_r_level (0-10). Up, down, or same are all allowed. The value holds
                        until its next update.
Rules checked:
  new_r: one row per step 0..N-1 in order; r_level 0-10; topic and reason not empty.
  updates: step is a valid message; changed_index is an EARLIER message (0 <= changed_index < step);
           new_r_level is 0-10; reason not empty; no message is updated twice in the same step.
  Counted, not blocked: changes to messages older than the last 20 (these must come from the agent's live-topic list).
N comes from datasets/thetatree-locomo-r/messages.csv (v1 file, used only for the count).
Prints counts of up, down and same updates.
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V1 = ROOT / "datasets" / "thetatree-locomo-r" / "messages.csv"
LAB = ROOT / "datasets" / "thetatree-locomo-r-v3" / "labels"
LEVELS = {str(k) for k in range(0, 11)}
WINDOW = 20  # current context: the last 20 messages (plus the agent's live-topic list, not checked here)


def check(sample, partial=False, lab=None, v1=None):
    lab = lab or LAB
    v1 = v1 or V1
    n = sum(1 for r in csv.DictReader(open(v1)) if r["sample_id"] == sample)
    problems = []
    new_rows = list(csv.DictReader(open(lab / f"{sample}_new_r.csv", encoding="utf-8")))
    up_rows = list(csv.DictReader(open(lab / f"{sample}_updates.csv", encoding="utf-8")))
    steps = [int(r["step"]) for r in new_rows]
    if partial:
        if steps != list(range(len(steps))):
            problems.append("new_r: steps must be 0,1,2,... in order with no gaps")
        n = len(steps)
    elif steps != list(range(n)):
        problems.append(f"new_r: need one row per step 0..{n-1} in order; got {len(steps)} rows")
    level = {}
    for r in new_rows:
        s = int(r["step"])
        lvl = r["r_level"].strip()
        if lvl not in LEVELS:
            problems.append(f"new_r step {s}: r_level '{lvl}' not 0-10")
        if not r["topic"].strip() or not r["reason"].strip():
            problems.append(f"new_r step {s}: empty topic or reason")
        if lvl in LEVELS:
            level[s] = int(lvl)
    by_step = {}
    for r in up_rows:
        by_step.setdefault(int(r["step"]), []).append(r)
    counts = {"up": 0, "down": 0, "same": 0}
    for step in sorted(by_step):
        if not (0 <= step < n):
            problems.append(f"updates: step {step} out of range")
            continue
        seen = set()
        for r in by_step[step]:
            j = int(r["changed_index"])
            if j in seen:
                problems.append(f"updates step {step}: message {j} updated twice in one step")
            seen.add(j)
            if not (0 <= j < step):
                problems.append(f"updates step {step}: message {j} is not an EARLIER message")
                continue
            if j < step - WINDOW + 1:
                counts["older_than_window"] = counts.get("older_than_window", 0) + 1
            if j not in level:
                problems.append(f"updates step {step}: message {j} has no new_r row")
                continue
            new = r["new_r_level"].strip()
            if new not in LEVELS:
                problems.append(f"updates step {step}: new_r_level '{new}' not 0-10")
                continue
            if not r["reason"].strip():
                problems.append(f"updates step {step}: empty reason")
            new = int(new)
            if new > level[j]:
                counts["up"] += 1
            elif new < level[j]:
                counts["down"] += 1
            else:
                counts["same"] += 1
            level[j] = new
    print(f"{sample}: messages {n}, new_r rows {len(new_rows)}, update rows {len(up_rows)}, "
          f"up {counts['up']}, down {counts['down']}, same {counts['same']}, "
          f"changes to messages older than the last {WINDOW} (from live-topic list) {counts.get('older_than_window', 0)}"
          f"{' (partial)' if partial else ''}")
    print("PROBLEMS:" if problems else "ALL CHECKS PASSED", *problems[:60], sep="\n")
    return 1 if problems else 0


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    return check(argv[1], partial="--partial" in argv[2:])


if __name__ == "__main__":
    sys.exit(main(sys.argv))
