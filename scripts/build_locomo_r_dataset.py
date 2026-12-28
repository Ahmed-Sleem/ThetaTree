"""Build and check the ThetaTree r-label dataset (LoCoMo-derived).

Inputs
  - raw LoCoMo file (not redistributed here): data/locomo/data/locomo10.json
    fetch with: bash scripts/fetch_datasets.sh locomo
  - per-conversation labels: datasets/thetatree-locomo-r/labels/<sample_id>.csv
  - split assignment:        datasets/thetatree-locomo-r/split.csv

Outputs (generated, committed)
  - datasets/thetatree-locomo-r/messages.csv   one row per message (5,882)
  - datasets/thetatree-locomo-r/probes.csv     one row per question (1,986)

The script recomputes score A from the raw file using rule R1-E and fails if the
label files disagree with the recomputation. No message text or question text is
written to the outputs.

Usage
  python scripts/build_locomo_r_dataset.py            # build + check
  python scripts/build_locomo_r_dataset.py --check    # check only, write nothing
"""
import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DS = ROOT / "datasets" / "thetatree-locomo-r"
RAW = ROOT / "data" / "locomo" / "data" / "locomo10.json"

EXPECTED_MESSAGES = 5882
EXPECTED_QUESTIONS = 1986
EXPECTED_REFS = 2820
EXPECTED_NO_EVIDENCE = 4
EXPECTED_ADVERSARIAL = 446

# Evidence ids that do not exist in their conversation. Rule R1-E drops them.
# Listed explicitly so that any other unresolved id fails the build.
KNOWN_UNRESOLVED = {("conv-42", "D10:19"), ("conv-47", "D4:36")}


def conv_messages(conv):
    keys = sorted(
        (k for k in conv if k.startswith("session_") and not k.endswith("date_time")),
        key=lambda k: int(k.split("_")[1]),
    )
    out = []
    for k in keys:
        for t in conv[k]:
            out.append((int(k.split("_")[1]), t["dia_id"]))
    return out


def normalise_evidence(ev_list):
    """Rule R1-E. Returns (ids_in_order, log) with each id once per question."""
    ids, log = [], []
    for e in ev_list:
        for tok in re.split(r"[;\s]+", e.strip()):
            if not tok:
                continue
            if tok == "D":
                log.append(("dropped_bare_token", tok))
                continue
            m = re.fullmatch(r"D:(\d+):(\d+)", tok)
            if m:
                fixed = f"D{m.group(1)}:{m.group(2)}"
                log.append(("typo_fixed", f"{tok}->{fixed}"))
                tok = fixed
            if tok == "D30:05":
                log.append(("typo_repaired", "D30:05->D30:5"))
                tok = "D30:5"
            if tok not in ids:
                ids.append(tok)
    return ids, log


def read_split():
    path = DS / "split.csv"
    with open(path, encoding="utf-8") as f:
        return {r["sample_id"]: r["split"] for r in csv.DictReader(f)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="check only, write nothing")
    args = ap.parse_args()

    if not RAW.exists():
        sys.exit(f"raw file missing: {RAW}. Run: bash scripts/fetch_datasets.sh locomo")

    convs = json.loads(RAW.read_text(encoding="utf-8"))
    split = read_split()
    failures = []
    message_rows, probe_rows = [], []
    totals = dict(messages=0, questions=0, refs=0, no_evidence=0, adversarial=0)

    for s in convs:
        sid = s["sample_id"]
        msgs = conv_messages(s["conversation"])
        N = len(msgs)
        pos = {dia: i for i, (_, dia) in enumerate(msgs)}
        session_of = {dia: sess for sess, dia in msgs}

        labels_path = DS / "labels" / f"{sid}.csv"
        with open(labels_path, encoding="utf-8") as f:
            labels = list(csv.DictReader(f))
        if len(labels) != N or [r["dia_id"] for r in labels] != [dia for _, dia in msgs]:
            failures.append(f"{sid}: label rows or dia_id order differ from raw file")
            continue

        # score A recomputation
        raw = defaultdict(float)
        ages_by_q = []
        for qi, q in enumerate(s["qa"]):
            ids, _ = normalise_evidence(q.get("evidence", []))
            resolved = [i for i in ids if i in pos]
            dropped = [i for i in ids if i not in pos]
            for i in dropped:
                if (sid, i) not in KNOWN_UNRESOLVED:
                    failures.append(f"{sid} q{qi}: evidence id {i} not in conversation (not in KNOWN_UNRESOLVED)")
            ages = []
            for i in resolved:
                d = N - 1 - pos[i]
                raw[i] += d
                ages.append(d)
            ages_by_q.append((qi, q, resolved, ages, dropped))
            totals["refs"] += len(resolved)
        mx = max(raw.values()) if raw else 0.0

        for r in labels:
            dia = r["dia_id"]
            i = int(r["msg_index"])
            if abs(float(r["A_raw"]) - raw.get(dia, 0.0)) > 0.01:
                failures.append(f"{sid} {dia}: A_raw {r['A_raw']} != recomputed {raw.get(dia, 0.0)}")
            want = round(raw.get(dia, 0.0) / mx, 4) if mx else 0.0
            if abs(float(r["A_norm"]) - want) > 0.0001:
                failures.append(f"{sid} {dia}: A_norm {r['A_norm']} != {want}")
            lvl = int(r["B_level"])
            if not 1 <= lvl <= 5 or abs(float(r["B_score"]) - (lvl - 1) / 4) > 0.006:
                failures.append(f"{sid} {dia}: B_level / B_score inconsistent")
            message_rows.append({
                "sample_id": sid,
                "msg_index": i,
                "session": session_of[dia],
                "dia_id": dia,
                "speaker": r["speaker"],
                "split": split.get(sid, ""),
                "A_raw": r["A_raw"],
                "A_norm": r["A_norm"],
                "B_level": r["B_level"],
                "B_score": r["B_score"],
                "B_reason": r["B_reason"],
                "notes": r["notes"],
                "batch_id": r["batch_id"],
                "rubric_version": r["rubric_version"],
            })
        totals["messages"] += N

        for qi, q, resolved, ages, dropped in ages_by_q:
            cat = q["category"]
            if cat == 5:
                ptype = "adversarial"
                totals["adversarial"] += 1
            elif not resolved:
                ptype = "no_evidence"
                totals["no_evidence"] += 1
            else:
                ptype = "answerable"
            totals["questions"] += 1
            probe_rows.append({
                "sample_id": sid,
                "question_index": qi,
                "category": cat,
                "probe_type": ptype,
                "n_evidence": len(resolved),
                "evidence_ids": ";".join(resolved),
                "evidence_sessions": ";".join(str(session_of[i]) for i in resolved),
                "evidence_ages": ";".join(str(a) for a in ages),
                "dropped_evidence_ids": ";".join(dropped),
            })

    # totals checks
    checks = [
        ("messages", EXPECTED_MESSAGES),
        ("questions", EXPECTED_QUESTIONS),
        ("refs", EXPECTED_REFS),
        ("no_evidence", EXPECTED_NO_EVIDENCE),
        ("adversarial", EXPECTED_ADVERSARIAL),
    ]
    for key, want in checks:
        if totals[key] != want:
            failures.append(f"total {key} = {totals[key]}, expected {want}")

    print("totals:", totals)
    for f in failures:
        print("FAIL:", f)
    if failures:
        sys.exit(1)
    print("all checks passed")

    if args.check:
        return

    with open(DS / "messages.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(message_rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(message_rows)
    with open(DS / "probes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(probe_rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(probe_rows)
    print("wrote messages.csv and probes.csv")


if __name__ == "__main__":
    main()
