"""Build the full r history of every message in ONE conversation from the label files. Read-only on labels.

Usage:  python scripts/build_r_trajectories.py conv-26 [--out data/derived/r_trajectories]
Input (checked first with check_topic_r.py rules, must pass):
  datasets/thetatree-locomo-r-v3/labels/<sample>_new_r.csv and <sample>_updates.csv
Output (local, git-ignored): <out>/<sample>_r_by_step.csv  with columns step,message_index,r_level
  one row for every pair (step t, message i <= t): the r of message i after step t has been processed.
  Total rows = N(N+1)/2 (for N messages). For N = 680 that is 231,220 rows.
  Also prints each message's history: the (step, value) pairs where its value changed.
Rule: the value of message i at step t is its last value at or before step t (carry forward).
Only the conversation's own labels are used. Nothing is shared across conversations.
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_topic_r  # noqa: E402


def build(sample, lab=None, v1=None):
    lab = lab or check_topic_r.LAB
    if check_topic_r.check(sample, partial=False, lab=lab, v1=v1) != 0:
        raise SystemExit("labels fail the checks; fix them first")
    new_rows = list(csv.DictReader(open(lab / f"{sample}_new_r.csv", encoding="utf-8")))
    up_rows = list(csv.DictReader(open(lab / f"{sample}_updates.csv", encoding="utf-8")))
    n = len(new_rows)
    arrive = {int(r["step"]): int(r["r_level"]) for r in new_rows}
    changes = {}  # step -> list of (index, value)
    for r in up_rows:
        changes.setdefault(int(r["step"]), []).append((int(r["changed_index"]), int(r["new_r_level"])))
    current = {}
    history = {i: [] for i in range(n)}
    rows = []
    for t in range(n):
        current[t] = arrive[t]
        history[t].append((t, arrive[t]))
        for j, v in changes.get(t, []):
            if current[j] != v:
                history[j].append((t, v))
            current[j] = v
        for i in range(t + 1):
            rows.append((t, i, current[i]))
    return n, rows, history


def main(argv):
    sample = argv[1]
    out_dir = Path(argv[argv.index("--out") + 1]) if "--out" in argv else check_topic_r.ROOT / "data" / "derived" / "r_trajectories"
    n, rows, history = build(sample)
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{sample}_r_by_step.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["step", "message_index", "r_level"])
        w.writerows(rows)
    print(f"{sample}: {n} messages, {len(rows)} (step, message) rows -> {out}")
    changed = sum(len(h) - 1 for h in history.values())
    print(f"value changes recorded: {changed}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
