"""Check the r-label dataset against the LoCoMo raw file.

Recomputes score A (evidence-based, rule R1-E) and checks score B's range and
its link to B_level. Exit code 0 means every conversation passes.

Usage: python scripts/check_r_labels.py [--data data/locomo/data/locomo10.json] [--labels data/derived/r_labels]
"""
import argparse, csv, json, re, sys, collections
from pathlib import Path

def messages(conv):
    keys = sorted((k for k in conv if k.startswith("session_") and not k.endswith("date_time")),
                  key=lambda k: int(k.split("_")[1]))
    return [t for k in keys for t in conv[k]]

def evidence_tokens(ev):
    for e in ev:
        for tok in re.split(r"[;\s]+", e.strip()):
            if not tok or tok == "D":
                continue
            m = re.fullmatch(r"D:(\d+):(\d+)", tok)
            if m:
                tok = f"D{m.group(1)}:{m.group(2)}"
            if tok == "D30:05":          # repaired typo (see research/DATASET_ISSUES.md)
                tok = "D30:5"
            yield tok

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/locomo/data/locomo10.json")
    ap.add_argument("--labels", default="data/derived/r_labels")
    a = ap.parse_args()
    convs = json.loads(Path(a.data).read_text())
    failures, grand = [], 0
    for s in convs:
        sid = s["sample_id"]
        msgs = messages(s["conversation"])
        N = len(msgs)
        pos = {t["dia_id"]: i for i, t in enumerate(msgs)}
        raw, refs = collections.defaultdict(float), 0
        for q in s["qa"]:
            seen = set()
            for tok in evidence_tokens(q.get("evidence", [])):
                if tok not in pos or tok in seen:
                    continue
                seen.add(tok); refs += 1
                raw[tok] += N - 1 - pos[tok]          # d(i) = N-1-msg_index
        grand += refs
        mx = max(raw.values()) if raw else 0
        rows = list(csv.DictReader(open(Path(a.labels) / f"{sid}.csv", encoding="utf-8")))
        if len(rows) != N or [r["dia_id"] for r in rows] != [t["dia_id"] for t in msgs]:
            failures.append(f"{sid}: rows/dia_id order differ from raw file")
        for r in rows:
            i = r["dia_id"]
            if abs(float(r["A_raw"]) - raw.get(i, 0)) > 0.01:
                failures.append(f"{sid} {i}: A_raw {r['A_raw']} != recomputed {raw.get(i, 0)}")
            want_norm = round(raw.get(i, 0) / mx, 4) if mx else 0.0
            if abs(float(r["A_norm"]) - want_norm) > 0.0001:
                failures.append(f"{sid} {i}: A_norm {r['A_norm']} != {want_norm}")
            lvl = int(r["B_level"])
            if not 1 <= lvl <= 5 or abs(float(r["B_score"]) - (lvl - 1) / 4) > 0.006:
                failures.append(f"{sid} {i}: B_level/B_score mismatch")
        print(f"{sid}: rows={len(rows)} refs={refs} {'OK' if not failures else ''}")
    print(f"grand total evidence references: {grand} (expected 2820)")
    if grand != 2820:
        failures.append("grand total is not 2820")
    for f in failures:
        print("FAIL:", f)
    sys.exit(1 if failures else 0)

if __name__ == "__main__":
    main()
