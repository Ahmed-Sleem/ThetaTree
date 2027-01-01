#!/usr/bin/env python3
"""Checker for round 9 labels (D67, D68): full rescoring with a 20-message future window.

Files per conversation (in datasets/thetatree-locomo-r-v4/labels/):
  <sample>_scores.txt   one line per step t = 0 .. N-2: "t s0 s1 ... st" (t+1 whole numbers, 0-10)
  <sample>_why.csv      header: step,message_index,score,future_index,quote
                        one row per score >= 7: exact quote (<= 15 words) from message future_index,
                        where step < future_index <= min(step + 20, N - 1)

Checks (any failure is an error; exit code 1):
  - line count = N - 1; step labels in order; t+1 whole numbers per line, each 0 to 10
  - copy guard: share of nonzero previous scores repeated exactly at the next step,
    averaged over steps, must not exceed 0.95 (a formula or copied file is caught here)
  - no single score value above 0.90 of all scores (degenerate file)
  - why rows: exact header; score matches the scores file and is >= 7; message_index <= step;
    future_index inside the window; quote <= 15 words and an exact substring of that message
  - coverage: every score >= 7 has exactly one why row, and there are no other why rows

Usage:
  python3 scripts/check_r_round9.py conv-49 [--labels DIR]
Needs data/locomo (fetch with scripts/fetch_datasets.sh locomo).
"""
import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

WINDOW = 20
MAX_WORDS = 15
STRONG = 7
MAX_COPY_SHARE = 0.95
MAX_VALUE_SHARE = 0.90
WHY_HEADER = ["step", "message_index", "score", "future_index", "quote"]


def norm(s):
    return " ".join(s.split())


def parse_scores(lines, n):
    """Return (rows, errors). rows[t] = list of t+1 ints when the line parses."""
    errors, rows = [], {}
    if len(lines) != n - 1:
        errors.append(f"expected {n - 1} score lines (N-1), got {len(lines)}")
    for idx, line in enumerate(lines):
        parts = line.split()
        if not parts:
            errors.append(f"line {idx}: empty")
            continue
        try:
            t = int(parts[0])
            vals = [int(x) for x in parts[1:]]
        except ValueError:
            errors.append(f"line {idx}: not whole numbers")
            continue
        if t != idx:
            errors.append(f"line {idx}: step label {t} out of order")
        if len(vals) != t + 1:
            errors.append(f"step {t}: expected {t + 1} scores, got {len(vals)}")
        bad = [v for v in vals if not 0 <= v <= 10]
        if bad:
            errors.append(f"step {t}: scores outside 0-10: {bad[:3]}")
        rows[t] = vals
    return rows, errors


def copy_share(rows):
    """Mean over steps t >= 1 of the share of NONZERO previous scores repeated exactly in step t.

    Zeros are ignored: a file full of zeros is legitimate. A formula or copied file repeats
    its nonzero scores step after step, and is caught here.
    """
    shares = []
    for t in range(1, (max(rows) + 1) if rows else 1):
        if t in rows and t - 1 in rows:
            prev, cur = rows[t - 1], rows[t][:t]
            nonzero = [i for i, v in enumerate(prev) if v > 0]
            if nonzero:
                shares.append(sum(cur[i] == prev[i] for i in nonzero) / len(nonzero))
    return sum(shares) / len(shares) if shares else 0.0


def check_why(why_rows, header, rows, texts, n):
    errors = []
    if header != WHY_HEADER:
        errors.append(f"why.csv header must be {','.join(WHY_HEADER)}")
    seen = set()
    for k, r in enumerate(why_rows, start=2):
        try:
            step, mi = int(r["step"]), int(r["message_index"])
            score, fi = int(r["score"]), int(r["future_index"])
        except (KeyError, ValueError, TypeError):
            errors.append(f"why row {k}: bad numbers")
            continue
        quote = r.get("quote") or ""
        if (step, mi) in seen:
            errors.append(f"why row {k}: duplicate (step {step}, message {mi})")
        seen.add((step, mi))
        if step not in rows or not (0 <= mi <= step):
            errors.append(f"why row {k}: message_index {mi} not in 0..{step}")
            continue
        if rows[step][mi] != score:
            errors.append(f"why row {k}: score {score} != scores file {rows[step][mi]} at step {step}")
        if score < STRONG:
            errors.append(f"why row {k}: score {score} below {STRONG}; only strong scores need a quote")
        if not (step < fi <= min(step + WINDOW, n - 1)):
            errors.append(f"why row {k}: future_index {fi} outside window of step {step}")
            continue
        if len(quote.split()) > MAX_WORDS:
            errors.append(f"why row {k}: quote longer than {MAX_WORDS} words")
        elif norm(quote) not in norm(texts[fi]):
            errors.append(f"why row {k}: quote is not an exact part of message {fi}")
    needed = {(t, i) for t, vals in rows.items() for i, v in enumerate(vals) if v >= STRONG}
    for t, i in sorted(needed - seen)[:10]:
        errors.append(f"missing why row for step {t}, message {i} (score >= {STRONG})")
    extra = seen - needed
    if extra:
        errors.append(f"{len(extra)} why rows without a strong score, e.g. {sorted(extra)[:3]}")
    return errors


def check(score_lines, why_rows, header, texts):
    """Pure check. texts[k] is the text of message k. Returns (errors, stats)."""
    n = len(texts)
    rows, errors = parse_scores(score_lines, n)
    values = Counter(v for vals in rows.values() for v in vals)
    total = sum(values.values())
    stats = {
        "messages": n,
        "steps": len(rows),
        "scores": total,
        "value_counts": {k: values.get(k, 0) for k in range(11)},
        "strong_scores": sum(c for k, c in values.items() if k >= STRONG),
        "why_rows": len(why_rows),
        "copy_share": round(copy_share(rows), 4),
    }
    if total:
        top_value, top_count = values.most_common(1)[0]
        stats["top_value_share"] = round(top_count / total, 4)
        if top_count / total > MAX_VALUE_SHARE:
            errors.append(f"score {top_value} is {top_count / total:.0%} of all scores (degenerate file)")
    if stats["copy_share"] > MAX_COPY_SHARE:
        errors.append(f"copy guard: {stats['copy_share']:.0%} of scores equal the previous step (formula or copied file)")
    errors += check_why(why_rows, header, rows, texts, n)
    return errors, stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sample")
    ap.add_argument("--labels", default="datasets/thetatree-locomo-r-v4/labels")
    args = ap.parse_args()
    root = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(root))
    from thetatree.locomo import load_locomo_text

    data = load_locomo_text(str(root / "data" / "locomo" / "data" / "locomo10.json"))
    texts = [m["text"] for m in data[args.sample]["messages"]]
    lab = root / args.labels
    scores = (lab / f"{args.sample}_scores.txt").read_text(encoding="utf-8").splitlines()
    with open(lab / f"{args.sample}_why.csv", newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        header = next(reader, [])
        why = [dict(zip(header, row)) for row in reader if row]
    errors, stats = check(scores, why, header, texts)
    print(f"{args.sample}: {stats}")
    for e in errors:
        print("ERROR", e)
    print("PASS" if not errors else f"FAIL ({len(errors)} errors)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
