"""Compare the blind recheck with the batch judgements for ONE conversation. Read-only.

Usage:  python scripts/recheck_r_v3.py conv-26
Reads:
  data/derived/r_v3_worksheets/<sample>_recheck.csv   columns: msg_index,r_level_recheck
  data/derived/r_v3_worksheets/<sample>_bNN.csv        columns: msg_index,r_level,...
Prints: agreement "X of Y" (exact level match) and each disagreement.
It changes no file. Run it AFTER writing the recheck file.
"""
import csv
import sys
from pathlib import Path

WS = Path(__file__).resolve().parent.parent / "data" / "derived" / "r_v3_worksheets"


def main(sample):
    rc_path = WS / f"{sample}_recheck.csv"
    if not rc_path.exists():
        sys.exit(f"FAILED: {rc_path} not found. Write the recheck file first.")
    batch = {}
    for bf in sorted(WS.glob(f"{sample}_b*.csv")):
        for r in csv.DictReader(open(bf, encoding="utf-8")):
            batch[int(r["msg_index"])] = r["r_level"].strip()
    recheck = list(csv.DictReader(open(rc_path, encoding="utf-8")))
    same, diffs, missing = 0, [], []
    for r in recheck:
        i = int(r["msg_index"])
        if i not in batch:
            missing.append(i)
            continue
        if batch[i] == r["r_level_recheck"].strip():
            same += 1
        else:
            diffs.append((i, batch[i], r["r_level_recheck"].strip()))
    total = len(recheck) - len(missing)
    print(f"{sample}: recheck agreement {same} of {total}")
    for i, a, b in diffs:
        print(f"  msg {i}: batch level {a}, recheck level {b}")
    if missing:
        print(f"  WARNING: msg_index not found in batch files: {missing}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
