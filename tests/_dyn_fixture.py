"""Builds a tiny offline fixture with the same file layout as the real data (for smoke tests).
Not a test module (leading underscore). Random numbers are NOT results."""
import csv
import gzip
import json
import os
import random

SAMPLES = [f"conv-{k}" for k in [26, 42, 43, 48, 49, 50, 30, 44, 41, 47]]
SPLIT = {"train": ["conv-26", "conv-42", "conv-43", "conv-48", "conv-49", "conv-50"],
         "dev": ["conv-30", "conv-44"], "test": ["conv-41", "conv-47"]}


def build(root, n_msgs=(12, 11, 13, 10, 12, 11, 9, 12, 10, 11), seed=0):
    rnd = random.Random(seed)
    os.makedirs(os.path.join(root, "datasets/thetatree-locomo-r/"), exist_ok=True)
    os.makedirs(os.path.join(root, "datasets/thetatree-locomo-r-v3/trajectories"), exist_ok=True)
    os.makedirs(os.path.join(root, "data/locomo/data"), exist_ok=True)
    locomo, msg_rows, split_rows = [], [], []
    for sample, n in zip(SAMPLES, n_msgs):
        turns = []
        for i in range(n):
            words = " ".join(rnd.choice(["trip", "dog", "job", "the", "we", "went", "to", "a", "park",
                                         "and", "Caroline", "new", "book", "music"])
                             for _ in range(rnd.randint(2, 30)))
            turns.append({"speaker": "A" if i % 2 == 0 else "B", "dia_id": f"D1:{i+1}",
                          "text": words})
        locomo.append({"sample_id": sample, "conversation": {"session_1": turns}, "qa": []})
        for i in range(n):
            msg_rows.append({"sample_id": sample, "msg_index": i, "dia_id": f"D1:{i+1}"})
        for k, v in SPLIT.items():
            if sample in v:
                split_rows.append({"sample_id": sample, "split": k, "status": "APPROVED"})
        rows = [(t, i, rnd.randint(0, 10)) for t in range(n) for i in range(t + 1)]
        with gzip.open(os.path.join(root, "datasets/thetatree-locomo-r-v3/trajectories",
                                    f"{sample}_r_by_step.csv.gz"), "wt", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["step", "message_index", "r_level"])
            w.writerows(rows)
    with open(os.path.join(root, "data/locomo/data/locomo10.json"), "w") as fh:
        json.dump(locomo, fh)
    with open(os.path.join(root, "datasets/thetatree-locomo-r/messages.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["sample_id", "msg_index", "dia_id"])
        w.writeheader(); w.writerows(msg_rows)
    with open(os.path.join(root, "datasets/thetatree-locomo-r/split.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["sample_id", "split", "status"])
        w.writeheader(); w.writerows(split_rows)
    return root
