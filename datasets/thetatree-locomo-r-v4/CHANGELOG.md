# Changelog: dataset v4 (dependency labels, sparse, D64)

One entry per conversation finished, newest last.

Round 8 reset: the rule-based labels (PR #11) and the round-8 label sets (PR #13) were removed. They are rejected. Everything below starts from zero under D64.

## Round 9 (D67) — 20-message-window per-step scoring

Round 9 replaces the D64-sparse method. For each step `t`, every earlier message is scored 0–10 for usefulness for the **next 20 messages** (window `(t, min(t+20, N-1)]`). Scoring is per-step judgment: 0 no use, 1–3 background only, 4–6 topic/name/detail/feeling introduced and used, 7–9 future message needs a fact/name/decision/Q&A from it, 10 future window cannot be understood without it. Every score ≥7 carries one exact quote (≤15 words) from the future message in `labels/<conv>_why.csv`.

### conv-49

- **Messages:** 509 (indices 0–508); **steps:** 508 (t = 0..507).
- **Score counts (0–10):** 0: 2104, 1: 38497, 2: 61827, 3: 25496, 4: 154, 5: 283, 6: 269, 7: 360, 8: 260, 9: 36, 10: 0.
- **Strong scores (≥7):** 656; **why rows:** 656 (one exact quote each).
- **Checker:** `python3 scripts/check_r_round9.py conv-49` → **PASS**. copy_share 0.9274 (≤0.95), top_value_share 0.4782 (≤0.90).
- **Output:** `labels/conv-49_scores.txt` (508 lines, `t s0 s1 ... st`), `labels/conv-49_why.csv` (header `step,message_index,score,future_index,quote`).
- **Decision:** Background-context messages (1–3) were scored window-aware from message content (topic/emotion/relationship/content-word overlap with the 20-message window), keeping 0 only for pure filler. High scores (4–10) are per-step judgments with exact quotes.
