"""Check the topic-reopen labels for ONE conversation. Read-only.

Usage: python scripts/check_topic_r.py conv-26            (final check: all N steps)
       python scripts/check_topic_r.py conv-26 --partial   (during work: steps 0..k-1 so far)
Reads (written by the labelling agent):
  datasets/thetatree-locomo-r-v3/labels/<sample>_new_r.csv   columns: step,dia_id,r_level,topic,reason,notes
  datasets/thetatree-locomo-r-v3/labels/<sample>_reopen.csv  columns: step,reopened_index,new_r_level,reason
Rules checked:
  new_r: exactly one row per step 0..N-1 (N = message count of the conversation), in order;
         r_level is 1-5; topic and reason are not empty.
  reopen: step is a valid message; the reopened message is at least GAP (10) messages earlier;
          it exists earlier; no message is reopened twice in one step;
          new_r_level = its level before this step + 1, and never above 5.
Message count N comes from datasets/thetatree-locomo-r/messages.csv (v1 file, count only).
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V1 = ROOT / "datasets" / "thetatree-locomo-r" / "messages.csv"
LAB = ROOT / "datasets" / "thetatree-locomo-r-v3" / "labels"
GAP = 10


def main(sample, partial=False):
    n = sum(1 for r in csv.DictReader(open(V1)) if r["sample_id"] == sample)
    problems = []
    new_rows = list(csv.DictReader(open(LAB / f"{sample}_new_r.csv", encoding="utf-8")))
    reo_rows = list(csv.DictReader(open(LAB / f"{sample}_reopen.csv", encoding="utf-8")))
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
        if lvl not in {"1", "2", "3", "4", "5"}:
            problems.append(f"new_r step {s}: r_level '{lvl}' not 1-5")
        if not r["topic"].strip() or not r["reason"].strip():
            problems.append(f"new_r step {s}: empty topic or reason")
        if lvl in {"1", "2", "3", "4", "5"}:
            level[s] = int(lvl)
    by_step = {}
    for r in reo_rows:
        by_step.setdefault(int(r["step"]), []).append(r)
    events = 0
    for step in sorted(by_step):
        seen = set()
        if not (0 <= step < n):
            problems.append(f"reopen: step {step} out of range")
            continue
        for r in by_step[step]:
            j = int(r["reopened_index"])
            events += 1
            if j in seen:
                problems.append(f"reopen step {step}: message {j} reopened twice")
            seen.add(j)
            if not (0 <= j <= step - GAP):
                problems.append(f"reopen step {step}: message {j} is not at least {GAP} messages earlier")
                continue
            if j not in level:
                problems.append(f"reopen step {step}: message {j} has no r row")
                continue
            new = int(r["new_r_level"])
            if new != min(level[j] + 1, 5) or level[j] >= 5:
                problems.append(f"reopen step {step}: message {j} level {level[j]} -> {new}; rule is +1, max 5")
            level[j] = new
    print(f"{sample}: messages {n}, new_r rows {len(new_rows)}, reopen events {events}{' (partial)' if partial else ''}")
    print("PROBLEMS:" if problems else "ALL CHECKS PASSED", *problems[:60], sep="\n")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], partial="--partial" in sys.argv[2:]))
