"""Build v2 of the ThetaTree LoCoMo r-label dataset from v1 outputs.

v1 is NOT changed. v2 reads datasets/thetatree-locomo-r/{messages,probes,split}.csv
and writes datasets/thetatree-locomo-r-v2/.

Changes in v2 (see datasets/thetatree-locomo-r-v2/README.md):
  1. Age bias in score A removed. A2 counts how many distinct questions cite a
     message (no multiplication by age), then divides by the largest count in the
     same conversation. The age-weighting of v1 is kept only in probes.csv
     (evidence_ages), so the forgetting curve can still be drawn.
  2. Skewed score B rescaled. B2 is the percentile rank of the v1 B_level across
     all messages (ties share the average rank). This changes spacing only; it adds
     no new judgement. The original B_level is kept.
  3. Decision D13: the D30:05 repair is dropped in v2. Question index 69 of
     conv-50 (raw ID "D30:05") has no evidence in v2. Its evidence is removed and
     it becomes probe_type no_evidence. Two other questions cite D30:5 directly and
     are unchanged.
  4. split.csv is copied unchanged from v1.

Usage
  python scripts/build_locomo_r_v2.py --check   # check only, write nothing
  python scripts/build_locomo_r_v2.py           # check, then write v2
"""
import argparse
import csv
import collections
import os
import shutil

V1 = "datasets/thetatree-locomo-r"
V2 = "datasets/thetatree-locomo-r-v2"

EXPECTED_V1 = {"messages": 5882, "questions": 1986, "refs": 2820}
EXPECTED_V2 = {"messages": 5882, "questions": 1986, "refs": 2819, "no_evidence": 5}


def read(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def build():
    msgs = read(f"{V1}/messages.csv")
    probes = read(f"{V1}/probes.csv")
    split = read(f"{V1}/split.csv")

    # --- checks on v1 inputs
    assert len(msgs) == EXPECTED_V1["messages"], len(msgs)
    assert len(probes) == EXPECTED_V1["questions"], len(probes)
    assert sum(int(r["n_evidence"]) for r in probes) == EXPECTED_V1["refs"]

    # --- D13: drop the D30:05 repair in v2
    dropped = 0
    for q in probes:
        if q["sample_id"] == "conv-50" and q["question_index"] == "69":
            assert q["evidence_ids"] == "D30:5", q["evidence_ids"]
            q["dropped_evidence_ids"] = "D30:05"
            q["evidence_ids"] = ""
            q["evidence_sessions"] = ""
            q["evidence_ages"] = ""
            q["n_evidence"] = "0"
            q["probe_type"] = "no_evidence"
            dropped += 1
    assert dropped == 1

    # --- checks on the v2 probes after D13
    assert sum(int(r["n_evidence"]) for r in probes) == EXPECTED_V2["refs"]
    assert sum(1 for r in probes if r["probe_type"] == "no_evidence") == EXPECTED_V2["no_evidence"]

    # --- A2: distinct questions citing each message
    cites = collections.Counter()
    for q in probes:
        seen = set(x for x in q["evidence_ids"].split(";") if x)
        for d in seen:
            cites[(q["sample_id"], d)] += 1

    n_per_conv = collections.Counter(r["sample_id"] for r in msgs)
    for r in msgs:
        r["_age"] = n_per_conv[r["sample_id"]] - 1 - int(r["msg_index"])
        r["_cites"] = cites[(r["sample_id"], r["dia_id"])]

    max_cites = collections.defaultdict(int)
    for r in msgs:
        max_cites[r["sample_id"]] = max(max_cites[r["sample_id"]], r["_cites"])
    for r in msgs:
        m = max_cites[r["sample_id"]]
        r["A2_norm"] = f"{(r['_cites'] / m) if m else 0:.4f}"

    # --- B2: percentile rank of B_level over all messages, ties averaged
    order = sorted(range(len(msgs)), key=lambda i: int(msgs[i]["B_level"]))
    ranks = [0.0] * len(msgs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and msgs[order[j + 1]]["B_level"] == msgs[order[i]]["B_level"]:
            j += 1
        avg = (i + j) / 2 + 1  # average 1-based rank of the tie group
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    n = len(msgs)
    for idx, r in enumerate(msgs):
        r["B2_pct"] = f"{(ranks[idx] - 1) / (n - 1):.4f}"

    # --- checks on v2 outputs
    for r in msgs:
        assert 0 <= float(r["A2_norm"]) <= 1
        assert 0 <= float(r["B2_pct"]) <= 1
    for sid in n_per_conv:
        vals = [float(r["A2_norm"]) for r in msgs if r["sample_id"] == sid]
        assert max(vals) in (0.0, 1.0), sid
    # B2 must be monotone in B_level
    by = collections.defaultdict(set)
    for r in msgs:
        by[int(r["B_level"])].add(float(r["B2_pct"]))
    levels = sorted(by)
    for a, b in zip(levels, levels[1:]):
        assert max(by[a]) < min(by[b]), (a, b)
    # split agreement
    smap = {r["sample_id"]: r["split"] for r in split}
    assert all(smap[r["sample_id"]] == r["split"] for r in msgs)

    out = []
    for r in msgs:
        out.append({
            "sample_id": r["sample_id"],
            "msg_index": r["msg_index"],
            "session": r["session"],
            "dia_id": r["dia_id"],
            "speaker": r["speaker"],
            "split": r["split"],
            "age": r["_age"],
            "cited_by_questions": r["_cites"],
            "A2_norm": r["A2_norm"],
            "B_level": r["B_level"],
            "B2_pct": r["B2_pct"],
            "B_reason": r["B_reason"],
            "rubric_version": r["rubric_version"],
        })
    return out, probes, split


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    out, probes, split = build()
    print(f"v2 rows: {len(out)} messages, {len(probes)} questions; checks passed")
    if args.check:
        return
    os.makedirs(V2, exist_ok=True)
    fields = list(out[0].keys())
    with open(f"{V2}/messages.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    fields_p = list(probes[0].keys())
    with open(f"{V2}/probes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields_p, lineterminator="\n")
        w.writeheader()
        w.writerows(probes)
    shutil.copy(f"{V1}/split.csv", f"{V2}/split.csv")
    print(f"wrote {V2}/messages.csv, probes.csv, split.csv")


if __name__ == "__main__":
    main()
