"""Data for the dynamic r pipeline (vision v4, research/VISION_V4_SPEC.md).

Inputs (all from the repo, nothing from citations or questions):
  datasets/thetatree-locomo-r-v4/trajectories/<sample>_r_by_step.csv.gz
      columns step,message_index,r_level : the carry-forward r(i, t) for every i <= t (0..10).
  datasets/thetatree-locomo-r-v4/labels/<sample>_refs.csv   (used only for the checks; the trajectory is the input)
  datasets/thetatree-locomo-r/split.csv                       (approved split)
  The message text comes from the LoCoMo file (fetched, not stored in the repo).

Numpy only. Nothing here reads citation counts, questions, or evidence.
"""
import csv
import gzip
import os
import re

import numpy as np

NEW_LABEL_DIR = os.path.join("datasets", "thetatree-locomo-r-v4")
V1_MESSAGES = os.path.join("datasets", "thetatree-locomo-r", "messages.csv")
SPLIT_CSV = os.path.join("datasets", "thetatree-locomo-r", "split.csv")

# The five fixed pairs used for grouped cross-validation (D51; same pairs as thetatree.locomo.FOLDS).
FOLD_PAIRS = [
    ("F1", ("conv-26", "conv-30")),
    ("F2", ("conv-41", "conv-42")),
    ("F3", ("conv-43", "conv-44")),
    ("F4", ("conv-47", "conv-48")),
    ("F5", ("conv-49", "conv-50")),
]


def read_split(path=SPLIT_CSV):
    """Return {'train': [...], 'dev': [...], 'test': [...]} with conversation ids in file order."""
    out = {"train": [], "dev": [], "test": []}
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            out[row["split"]].append(row["sample_id"])
    return out


def load_trajectory(sample, root=".", label_dir=NEW_LABEL_DIR):
    """Return (n, R) for one conversation. R is an (n, n) float array with R[t, i] = r(i, t)
    for i <= t and NaN for i > t. Values are whole numbers 0..10."""
    path = os.path.join(root, label_dir, "trajectories", f"{sample}_r_by_step.csv.gz")
    rows = []
    with gzip.open(path, "rt", newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows.append((int(r["step"]), int(r["message_index"]), int(r["r_level"])))
    n = max(t for t, _, _ in rows) + 1
    R = np.full((n, n), np.nan)
    for t, i, v in rows:
        R[t, i] = v
    expected = n * (n + 1) // 2
    if len(rows) != expected:
        raise ValueError(f"{sample}: {len(rows)} rows, expected {expected} (one per pair i <= t)")
    if np.isnan(R[np.tril_indices(n)]).any():
        raise ValueError(f"{sample}: missing values inside the lower triangle")
    if np.nanmin(R) < 0 or np.nanmax(R) > 10:
        raise ValueError(f"{sample}: values outside 0..10")
    return n, R


def check_dia_ids(sample, dia_ids_in_order, root="."):
    """Check that the trajectory's message order matches the v1 message table (dia_id order)."""
    path = os.path.join(root, V1_MESSAGES)
    with open(path, newline="", encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if r["sample_id"] == sample]
    ref = [r["dia_id"] for r in sorted(rows, key=lambda r: int(r["msg_index"]))]
    if list(dia_ids_in_order) != ref:
        raise ValueError(f"{sample}: message order differs from {V1_MESSAGES}")
    return len(ref)


def word_counts(text_messages):
    """Words per message from the LoCoMo message texts (list of str, in order)."""
    return np.array([max(1, len(re.findall(r"\S+", t))) for t in text_messages], dtype=float)
