"""Merge the batch files of ONE conversation into its final label file.

Usage:  python scripts/merge_r_v3.py conv-26
Input:
  data/derived/r_v3_worksheets/<sample>_skeleton.csv   (from make_r_v3_worksheet.py)
  data/derived/r_v3_worksheets/<sample>_b01.csv, _b02.csv, ...
      each has the columns: msg_index,r_level,r_reason,notes
      (msg_index = position in the conversation; notes = UNSURE or empty)
Output:
  datasets/thetatree-locomo-r-v3/labels/<sample>.csv
It checks: every msg_index 0..N-1 appears exactly once; each batch has at most 40 rows;
r_level is 1-5; r_reason is not empty. It computes r_score = (r_level-1)/4 (arithmetic only).
It fails and writes nothing if any check fails.
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WS = ROOT / "data" / "derived" / "r_v3_worksheets"
OUT = ROOT / "datasets" / "thetatree-locomo-r-v3" / "labels"
COLS = ["sample_id", "msg_index", "session", "dia_id", "speaker", "split",
        "A_raw", "A_norm", "r_level", "r_score", "r_reason", "notes", "batch_id", "rubric_version"]


def main(sample):
    skel = list(csv.DictReader(open(WS / f"{sample}_skeleton.csv", encoding="utf-8")))
    n = len(skel)
    by_idx = {}
    batch_files = sorted(WS.glob(f"{sample}_b*.csv"))
    if not batch_files:
        sys.exit("FAILED: no batch files found")
    errors = []
    for bf in batch_files:
        bid = f"{sample}_{bf.stem.split('_')[-1]}"
        rows = list(csv.DictReader(open(bf, encoding="utf-8")))
        if len(rows) > 40:
            errors.append(f"{bf.name}: {len(rows)} rows (max 40)")
        for r in rows:
            idx = int(r["msg_index"])
            if idx in by_idx:
                errors.append(f"msg_index {idx} appears twice")
            lvl = r["r_level"].strip()
            if lvl not in {"1", "2", "3", "4", "5"}:
                errors.append(f"msg_index {idx}: r_level '{lvl}' not 1-5")
            if not r["r_reason"].strip():
                errors.append(f"msg_index {idx}: empty r_reason")
            by_idx[idx] = (r, bid)
    missing = [i for i in range(n) if i not in by_idx]
    if missing:
        errors.append(f"{len(missing)} messages not labelled, first: {missing[:5]}")
    if errors:
        print("FAILED, nothing written:")
        for e in errors[:40]:
            print(" -", e)
        sys.exit(1)
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / f"{sample}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for s in skel:
            i = int(s["msg_index"])
            r, bid = by_idx[i]
            lvl = int(r["r_level"])
            w.writerow({**s, "r_level": lvl, "r_score": f"{(lvl - 1) / 4:.2f}",
                        "r_reason": r["r_reason"].strip(), "notes": r["notes"].strip(),
                        "batch_id": bid, "rubric_version": "R1"})
    print(f"{sample}: wrote {n} rows to {OUT / (sample + '.csv')}")


if __name__ == "__main__":
    main(sys.argv[1])
