"""Messages-only worksheet for ONE conversation, for the topic-reopen labelling (dataset v3).

Usage:  python scripts/make_topic_worksheet.py conv-26
Writes: data/derived/topic_worksheets/<sample>.md  (local, git-ignored)
Lines look like:  [12] s2 D2:5 Melanie: text  [image caption: ...]
It never writes questions, evidence lists, citation counts (A) or old judgements (B).
Refuses to overwrite an existing worksheet.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "locomo" / "data" / "locomo10.json"
OUT = ROOT / "data" / "derived" / "topic_worksheets"


def main(sample):
    raw = {c["sample_id"]: c for c in json.load(open(RAW))}
    conv = raw[sample]["conversation"]
    keys = sorted((k for k in conv if k.startswith("session_") and not k.endswith("date_time")),
                  key=lambda k: int(k.split("_")[1]))
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"{sample}.md"
    if out.exists():
        sys.exit(f"REFUSED: {out} exists. Do not recreate it; it may hold your work.")
    lines, i = [f"# Worksheet {sample} (messages only, in order)", ""], 0
    for k in keys:
        sess = int(k.split("_")[1])
        for t in conv[k]:
            cap = t.get("blip_caption")
            lines.append(f"[{i}] s{sess} {t['dia_id']} {t['speaker']}: {t['text']}" +
                         (f"  [image caption: {cap}]" if cap else ""))
            i += 1
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{sample}: {i} messages -> {out}")


if __name__ == "__main__":
    main(sys.argv[1])
