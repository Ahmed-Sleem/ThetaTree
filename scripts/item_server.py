#!/usr/bin/env python3
"""Item server for round 10 labelling (D70): one small item at a time, random order, checked answers.

An ITEM is one later message j of one conversation, with a list of candidate earlier messages i < j.
The labeller reads j and the candidates, and writes ONE answer file with the earlier messages that j refers to:
  datasets/thetatree-locomo-r-v4/answers/<item_id>.json
  {"refs": [{"i": 12, "score": 8, "quote_j": "exact text from j", "quote_i": "exact text from i"}]}
  An empty "refs" list means: j refers to no earlier message.

Item texts live in data/items/ (git-ignored: message text is not stored in the repo).
Canary keys (answers the assistant has read by hand) live in data/private/canary_keys.json (never committed, never shown).

Commands:
  build   --seed 10 --samples conv-49,conv-42,conv-48     write items and the served queue
  next                                                    print the next unanswered item
  check   <item_id>                                       validate one answer file, print errors
  status                                                  counts, validation errors, canary recall and precision

Checks on every answer (refused if any fail): JSON shape; i is an int with 0 <= i < j; score is an int 1..10;
quote_j and quote_i are exact parts of their messages (whitespace-normalised), at most 15 words each;
no duplicate i. Off-candidate refs are allowed but counted (they show search misses).
"""
import argparse
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ITEMS = ROOT / "data" / "items"
ANSWERS = ROOT / "datasets" / "thetatree-locomo-r-v4" / "answers"
CANARY_KEYS = ROOT / "data" / "private" / "canary_keys.json"
CANDIDATES_TOP = 8
CANDIDATES_RANDOM = 4
MAX_WORDS = 15
NEEDED = 4  # a ref with score >= 4 counts as "needed" when scored against a canary key
WORD = re.compile(r"[a-z]{3,}")


def norm(s):
    return " ".join(s.split())


def tokens(s):
    return set(WORD.findall(s.lower()))


def candidates(texts, df, j, rng):
    """Lexical candidates (rare shared words, from the search tool) plus random earlier messages.

    This only chooses what the labeller is SHOWN. The labeller decides what j refers to.
    """
    tj = tokens(texts[j])
    scored = []
    for i in range(j):
        shared = tj & tokens(texts[i])
        if shared:
            scored.append((sum(1.0 / df[w] for w in shared), i))
    scored.sort(reverse=True)
    top = [i for _, i in scored[:CANDIDATES_TOP]]
    pool = [i for i in range(j) if i not in top]
    rand = rng.sample(pool, min(CANDIDATES_RANDOM, len(pool)))
    return sorted(set(top) | set(rand))


def make_items(texts_by_sample, seed):
    """Return the served queue: item dicts in seeded random order (reproducible for the same seed)."""
    rng = random.Random(seed)
    items = []
    for sample, texts in texts_by_sample.items():
        df = {}
        for t in texts:
            for w in tokens(t):
                df[w] = df.get(w, 0) + 1
        for j in range(1, len(texts)):
            items.append({
                "id": f"{sample}-{j:04d}",
                "sample": sample,
                "j": j,
                "cand": candidates(texts, df, j, rng),
            })
    rng.shuffle(items)
    return items


def render(item, texts):
    j = item["j"]
    lines = [
        f"# Item {item['id']}",
        "",
        f"Message j = {j} (the message to judge):",
        f"  {texts[j]}",
        "",
        "Earlier messages to check (candidates; you may search the dump for others with i < j):",
    ]
    for i in item["cand"]:
        lines.append(f"  [{i}] {texts[i]}")
    lines += [
        "",
        f"Write datasets/thetatree-locomo-r-v4/answers/{item['id']}.json with:",
        '  {"refs": [{"i": <int, i < j>, "score": <1 to 10>, "quote_j": "<exact, <= 15 words, from j>", '
        '"quote_i": "<exact, <= 15 words, from i>"}]}',
        'If j refers to no earlier message, write {"refs": []}.',
    ]
    return "\n".join(lines) + "\n"


def validate(answer, j, texts):
    """Return (errors, refs). texts is the list of all messages of the conversation."""
    errors = []
    refs = answer.get("refs") if isinstance(answer, dict) else None
    if not isinstance(refs, list):
        return ['top-level "refs" must be a list'], []
    seen = set()
    good = []
    for k, r in enumerate(refs):
        if not isinstance(r, dict):
            errors.append(f"ref {k}: not an object")
            continue
        i, score = r.get("i"), r.get("score")
        if not isinstance(i, int) or isinstance(i, bool) or not 0 <= i < j:
            errors.append(f"ref {k}: i must be an int with 0 <= i < {j}")
            continue
        ok = True
        if not isinstance(score, int) or isinstance(score, bool) or not 1 <= score <= 10:
            errors.append(f"ref {k}: score must be an int 1..10")
            ok = False
        if i in seen:
            errors.append(f"ref {k}: duplicate i {i}")
            ok = False
        seen.add(i)
        for field, idx in (("quote_j", j), ("quote_i", i)):
            q = r.get(field)
            if not isinstance(q, str) or not q.strip():
                errors.append(f"ref {k}: {field} missing")
                ok = False
            elif len(q.split()) > MAX_WORDS:
                errors.append(f"ref {k}: {field} longer than {MAX_WORDS} words")
                ok = False
            elif norm(q) not in norm(texts[idx]):
                errors.append(f"ref {k}: {field} is not an exact part of message {idx}")
                ok = False
        if ok:
            good.append(r)
    return errors, good


def load_answer(item_id):
    path = ANSWERS / f"{item_id}.json"
    if not path.exists():
        return None, f"no answer file {path.name}"
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except json.JSONDecodeError as e:
        return None, f"invalid JSON: {e}"


def canary_score(refs, key):
    """key: {"needed": [i, ...]} from the assistant's own reading. Returns (recall, precision)."""
    need = set(key["needed"])
    pred = {r["i"] for r in refs if r.get("score", 0) >= NEEDED}
    hit = len(pred & need)
    recall = hit / len(need) if need else 1.0
    precision = hit / len(pred) if pred else (1.0 if not need else 0.0)
    return recall, precision


def load_texts(samples):
    sys.path.insert(0, str(ROOT))
    from thetatree.locomo import load_locomo_text
    data = load_locomo_text(str(ROOT / "data" / "locomo" / "data" / "locomo10.json"))
    return {s: [m["text"] for m in data[s]["messages"]] for s in samples}


def load_queue():
    return json.loads((ITEMS / "queue.json").read_text(encoding="utf-8"))


def cmd_build(a):
    samples = a.samples.split(",")
    texts = load_texts(samples)
    queue = make_items(texts, a.seed)
    ITEMS.mkdir(parents=True, exist_ok=True)
    for item in queue:
        (ITEMS / f"{item['id']}.md").write_text(render(item, texts[item["sample"]]), encoding="utf-8")
    (ITEMS / "queue.json").write_text(json.dumps(queue, indent=1), encoding="utf-8")
    print(f"built {len(queue)} items for {samples} (seed {a.seed}); queue in {ITEMS / 'queue.json'}")
    return 0


def cmd_next(a):
    for item in load_queue():
        if not (ANSWERS / f"{item['id']}.json").exists():
            print(ITEMS / f"{item['id']}.md")
            return 0
    print("no unanswered items")
    return 0


def cmd_check(a):
    queue = {it["id"]: it for it in load_queue()}
    item = queue.get(a.item_id)
    if item is None:
        print(f"unknown item {a.item_id}")
        return 1
    texts = load_texts([item["sample"]])[item["sample"]]
    answer, err = load_answer(a.item_id)
    if err:
        print("ERROR", err)
        return 1
    errors, refs = validate(answer, item["j"], texts)
    for e in errors:
        print("ERROR", e)
    off = sum(1 for r in refs if r["i"] not in item["cand"])
    print(f"{a.item_id}: {len(refs)} valid refs, {off} off-candidate")
    print("PASS" if not errors else f"FAIL ({len(errors)} errors)")
    return 1 if errors else 0


def cmd_status(a):
    queue = load_queue()
    keys = json.loads(CANARY_KEYS.read_text(encoding="utf-8")) if CANARY_KEYS.exists() else {}
    texts = load_texts(sorted({it["sample"] for it in queue}))
    answered = bad = 0
    recalls, precs = [], []
    for item in queue:
        answer, err = load_answer(item["id"])
        if err:
            continue
        answered += 1
        errors, refs = validate(answer, item["j"], texts[item["sample"]])
        if errors:
            bad += 1
        if item["id"] in keys:
            r, p = canary_score(refs, keys[item["id"]])
            recalls.append(r)
            precs.append(p)
    print(f"items {len(queue)}, answered {answered}, with validation errors {bad}")
    if recalls:
        print(f"canaries {len(recalls)}: mean recall {sum(recalls) / len(recalls):.2f}, "
              f"mean precision {sum(precs) / len(precs):.2f}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--seed", type=int, default=10)
    b.add_argument("--samples", default="conv-49,conv-42,conv-48")
    b.set_defaults(fn=cmd_build)
    sub.add_parser("next").set_defaults(fn=cmd_next)
    c = sub.add_parser("check")
    c.add_argument("item_id")
    c.set_defaults(fn=cmd_check)
    sub.add_parser("status").set_defaults(fn=cmd_status)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
