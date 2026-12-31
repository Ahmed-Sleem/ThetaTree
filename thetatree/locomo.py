"""Load LoCoMo text and the ThetaTree label tables (CONTRACT_V3 §4).

Text comes from the original LoCoMo file (not stored in this repo; fetched by
scripts/fetch_datasets.sh into data/locomo). Labels and splits come from
datasets/thetatree-locomo-r-v2/ (CSV). Messages are aligned by dia_id and
checked against messages.csv, so a mismatch stops the run.
"""
import csv
import json
import os
import re

FOLDS = [
    ("F1", ("conv-26", "conv-30")),
    ("F2", ("conv-41", "conv-42")),
    ("F3", ("conv-43", "conv-44")),
    ("F4", ("conv-47", "conv-48")),
    ("F5", ("conv-49", "conv-50")),
]
ADVERSARIAL = "adversarial"


def load_locomo_text(path):
    """Return {sample_id: {"messages": [...], "qa": [...]}}.

    messages: list of dicts (dia_id, session, speaker, text) in conversation order
    (sessions by number, turns in file order). qa: the LoCoMo qa list as stored.
    """
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    out = {}
    for sample in data:
        conv = sample["conversation"]
        sessions = sorted(
            (int(m.group(1)), k) for k in conv
            for m in [re.fullmatch(r"session_(\d+)", k)] if m
        )
        msgs = []
        for num, key in sessions:
            for turn in conv[key]:
                msgs.append({"dia_id": turn["dia_id"], "session": num,
                             "speaker": turn.get("speaker", ""), "text": turn["text"]})
        out[sample["sample_id"]] = {"messages": msgs, "qa": sample["qa"]}
    return out


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load_tables(dataset_dir):
    """Return (messages_rows, probe_rows, split_rows) from the v2 dataset."""
    return (read_csv(os.path.join(dataset_dir, "messages.csv")),
            read_csv(os.path.join(dataset_dir, "probes.csv")),
            read_csv(os.path.join(dataset_dir, "split.csv")))


def align_messages(text_by_conv, message_rows):
    """Check that every label row has a LoCoMo message with the same dia_id and
    position, and return {sample_id: [text, ...]} in msg_index order.
    Raises ValueError on any mismatch (no silent fallback)."""
    out = {}
    for row in message_rows:
        sid = row["sample_id"]
        out.setdefault(sid, []).append(row)
    texts = {}
    for sid, rows in out.items():
        rows.sort(key=lambda r: int(r["msg_index"]))
        if [int(r["msg_index"]) for r in rows] != list(range(len(rows))):
            raise ValueError(f"{sid}: msg_index is not 0..n-1")
        msgs = text_by_conv[sid]["messages"]
        if len(msgs) != len(rows):
            raise ValueError(f"{sid}: {len(msgs)} LoCoMo messages vs {len(rows)} label rows")
        for m, r in zip(msgs, rows):
            if m["dia_id"] != r["dia_id"]:
                raise ValueError(f"{sid}: dia_id mismatch {m['dia_id']} vs {r['dia_id']}")
        texts[sid] = [m["text"] for m in msgs]
    return texts


def answerable_probes(probe_rows, split_by_conv=None):
    """Answerable probes (adversarial and no_evidence excluded from recall)."""
    out = []
    for r in probe_rows:
        if r["probe_type"] != "answerable":
            continue
        out.append({
            "sample_id": r["sample_id"],
            "question_index": int(r["question_index"]),
            "evidence": [e for e in r["evidence_ids"].split(";") if e],
        })
    return out


def probe_counts(probe_rows):
    counts = {}
    for r in probe_rows:
        counts[r["probe_type"]] = counts.get(r["probe_type"], 0) + 1
    return counts
