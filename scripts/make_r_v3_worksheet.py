"""Make the messages-only worksheet and the empty label skeleton for ONE LoCoMo conversation.

Usage:  python scripts/make_r_v3_worksheet.py conv-26
Writes (both git-ignored / local work files):
  data/derived/r_v3_worksheets/<sample>.md      messages ONLY, in order, for judging r
  data/derived/r_v3_worksheets/<sample>_skeleton.csv   one row per message, r fields EMPTY,
        A_raw and A_norm copied from v1 (A is a computed count, not a judgement)

It never writes questions, evidence lists, or the v1 B_level / B_reason values.
Run it only once per conversation; it refuses to overwrite an existing skeleton or final label file.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "locomo" / "data" / "locomo10.json"
V1 = ROOT / "datasets" / "thetatree-locomo-r" / "messages.csv"
SPLIT = ROOT / "datasets" / "thetatree-locomo-r" / "split.csv"
OUT_MD = ROOT / "data" / "derived" / "r_v3_worksheets"
OUT_CSV = ROOT / "datasets" / "thetatree-locomo-r-v3" / "labels"  # final labels, written by merge_r_v3.py
COLS = ["sample_id", "msg_index", "session", "dia_id", "speaker", "split",
        "A_raw", "A_norm", "r_level", "r_score", "r_reason", "notes", "batch_id", "rubric_version"]


def messages_of(conv):
    keys = sorted((k for k in conv if k.startswith("session_") and not k.endswith("date_time")),
                  key=lambda k: int(k.split("_")[1]))
    for k in keys:
        for t in conv[k]:
            yield int(k.split("_")[1]), t


def main(sample):
    raw = {c["sample_id"]: c for c in json.load(open(RAW))}
    conv = raw[sample]["conversation"]
    split = {r["sample_id"]: r["split"] for r in csv.DictReader(open(SPLIT))}[sample]
    v1 = {r["dia_id"]: r for r in csv.DictReader(open(V1)) if r["sample_id"] == sample}
    OUT_MD.mkdir(parents=True, exist_ok=True)
    OUT_CSV.mkdir(parents=True, exist_ok=True)
    out_csv = OUT_MD / f"{sample}_skeleton.csv"
    final = OUT_CSV / f"{sample}.csv"
    if final.exists():
        sys.exit(f"REFUSED: {final} already exists. This conversation is done.")
    if out_csv.exists() and any(True for _ in list(csv.DictReader(open(out_csv)))):
        sys.exit(f"REFUSED: {out_csv} already exists. Do not recreate it; it holds your work.")
    lines = [f"# Worksheet {sample} (messages only; judge r with rubric R1, one message at a time)", ""]
    rows = []
    for i, (sess, t) in enumerate(messages_of(conv)):
        cap = t.get("blip_caption")
        text = t["text"]
        lines.append(f"[{i}] s{sess} {t['dia_id']} {t['speaker']}: {text}" +
                     (f"  [image caption: {cap}]" if cap else ""))
        a = v1.get(t["dia_id"], {})
        rows.append({"sample_id": sample, "msg_index": i, "session": sess, "dia_id": t["dia_id"],
                     "speaker": t["speaker"], "split": split, "A_raw": a.get("A_raw", ""),
                     "A_norm": a.get("A_norm", ""), "r_level": "", "r_score": "", "r_reason": "",
                     "notes": "", "batch_id": "", "rubric_version": "R1"})
    assert len(rows) == len(v1), f"message count {len(rows)} != v1 {len(v1)}"
    (OUT_MD / f"{sample}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    print(f"{sample}: {len(rows)} messages -> {OUT_MD / (sample + '.md')} and {out_csv}")


if __name__ == "__main__":
    main(sys.argv[1])
