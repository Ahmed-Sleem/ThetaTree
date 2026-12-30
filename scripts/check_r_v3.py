"""Check the r-v3 label files. Read-only. Usage: python scripts/check_r_v3.py [conv-26 ...]
Checks per conversation: row count = v1 message count; dia_id order = v1; A_raw/A_norm = v1;
every r_level is 1-5; r_score = (r_level-1)/4; r_reason non-empty; no empty r_level.
Prints the UNSURE share (stop if above 10%) and the level distribution."""
import csv
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V1 = ROOT / "datasets" / "thetatree-locomo-r" / "messages.csv"
LAB = ROOT / "datasets" / "thetatree-locomo-r-v3" / "labels"


def main(samples):
    v1 = list(csv.DictReader(open(V1)))
    problems = []
    all_levels = Counter()
    for s in samples:
        f = LAB / f"{s}.csv"
        ref = [r for r in v1 if r["sample_id"] == s]
        rows = list(csv.DictReader(open(f)))
        if len(rows) != len(ref):
            problems.append(f"{s}: rows {len(rows)} != {len(ref)}")
            continue
        unsure = 0
        for r, v in zip(rows, ref):
            if r["dia_id"] != v["dia_id"] or r["A_raw"] != v["A_raw"] or r["A_norm"] != v["A_norm"]:
                problems.append(f"{s} msg {r['msg_index']}: id or A differs from v1")
            lvl = r["r_level"]
            if lvl not in {"1", "2", "3", "4", "5"}:
                problems.append(f"{s} msg {r['msg_index']}: r_level '{lvl}' not 1-5")
                continue
            if abs(float(r["r_score"]) - (int(lvl) - 1) / 4) > 1e-9:
                problems.append(f"{s} msg {r['msg_index']}: r_score does not match r_level")
            if not r["r_reason"].strip():
                problems.append(f"{s} msg {r['msg_index']}: empty r_reason")
            if r["notes"].strip() == "UNSURE":
                unsure += 1
            all_levels[lvl] += 1
        print(f"{s}: rows {len(rows)}, UNSURE {unsure} ({100 * unsure / max(len(rows), 1):.1f}%)")
    print("level counts:", dict(sorted(all_levels.items())))
    print("PROBLEMS:" if problems else "ALL CHECKS PASSED", *problems[:50], sep="\n")
    return 1 if problems else 0


if __name__ == "__main__":
    args = sys.argv[1:] or [f"conv-{n}" for n in (26, 30, 41, 42, 43, 44, 47, 48, 49, 50)]
    sys.exit(main(args))
