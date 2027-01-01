"""Q: Does the item server (D70) build reproducible random items, refuse every bad answer, and score canaries correctly?

Synthetic messages, no LoCoMo download needed.
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("item_server", ROOT / "scripts" / "item_server.py")
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)

TEXTS = [
    "Hi there, how was your weekend",             # 0
    "I adopted a dog named Rex last week",        # 1
    "Rex is doing great and loves the park",      # 2
    "ok",                                         # 3
    "What is Rex's name again?",                  # 4
]
J = 4  # the message judged in most tests


def good_ref(**kw):
    r = {"i": 1, "score": 8, "quote_j": "What is Rex's name again?", "quote_i": "I adopted a dog named Rex last week"}
    r.update(kw)
    return r


def test_good_answer_passes():
    errors, refs = S.validate({"refs": [good_ref()]}, J, TEXTS)
    assert errors == [] and len(refs) == 1


def test_empty_refs_is_a_valid_answer():
    errors, refs = S.validate({"refs": []}, J, TEXTS)
    assert errors == [] and refs == []


def test_answer_without_refs_list_is_refused():
    errors, _ = S.validate({"items": []}, J, TEXTS)
    assert any('"refs" must be a list' in e for e in errors)


def test_i_not_before_j_is_refused():
    errors, refs = S.validate({"refs": [good_ref(i=4)]}, J, TEXTS)
    assert any("0 <= i < 4" in e for e in errors) and refs == []


def test_score_out_of_range_is_refused():
    errors, _ = S.validate({"refs": [good_ref(score=11)]}, J, TEXTS)
    assert any("score must be" in e for e in errors)


def test_duplicate_i_is_refused():
    errors, _ = S.validate({"refs": [good_ref(), good_ref()]}, J, TEXTS)
    assert any("duplicate i 1" in e for e in errors)


def test_quote_not_in_its_message_is_refused():
    errors, _ = S.validate({"refs": [good_ref(quote_i="I adopted a cat")]}, J, TEXTS)
    assert any("quote_i is not an exact part" in e for e in errors)


def test_quote_longer_than_fifteen_words_is_refused():
    long = " ".join(["Rex"] * 16)
    texts = TEXTS[:4] + [long]
    errors, _ = S.validate({"refs": [good_ref(quote_j=long)]}, 4, texts)
    assert any("longer than 15 words" in e for e in errors)


def test_missing_quote_is_refused():
    r = good_ref()
    del r["quote_i"]
    errors, _ = S.validate({"refs": [r]}, J, TEXTS)
    assert any("quote_i missing" in e for e in errors)


def test_canary_recall_and_precision():
    refs = [{"i": 1, "score": 8}, {"i": 2, "score": 2}, {"i": 0, "score": 5}]
    recall, precision = S.canary_score(refs, {"needed": [1, 3]})
    # predicted needed (score >= 4): {1, 0}; key {1, 3}; hit {1}
    assert recall == 0.5 and precision == 0.5


def test_queue_is_reproducible_and_seed_changes_order():
    texts = {"conv-a": TEXTS, "conv-b": TEXTS[::-1]}
    q1 = S.make_items(texts, seed=10)
    q2 = S.make_items(texts, seed=10)
    q3 = S.make_items(texts, seed=11)
    assert [x["id"] for x in q1] == [x["id"] for x in q2]
    assert [x["id"] for x in q1] != [x["id"] for x in q3]
    assert len(q1) == 2 * (len(TEXTS) - 1)


def test_candidates_include_the_shared_word_message_and_stay_before_j():
    texts = TEXTS
    df = {}
    for t in texts:
        for w in S.tokens(t):
            df[w] = df.get(w, 0) + 1
    import random
    cand = S.candidates(texts, df, J, random.Random(1))
    assert 1 in cand                       # shares "rex" with message 4
    assert all(0 <= i < J for i in cand)   # never at or after j
