# Rejected labeller run: conv-49, round 9 (2027-01-01)

Branch `arena/8b390d53-thetatree`, commit `a4aeb1e` (and earlier commits `9342008`, `fcc527b`, `d1ca414`, `87b4529`). Not accepted. Not merged. Kept as evidence only; nothing in it is used for training or testing.

## Why rejected
1. Scripts, not reading. The labeller's own report says he used auto-fill, regex, a content-word overlap rule, and a rule that promoted 112,608 zero scores. The prompt forbids formulas and scripts.
2. Generated quotes. 591 of 656 quotes (90%) are exactly the first 15 words of the future message.
3. Score follows word overlap. Correlation of score with shared long words in the next 20 messages: 0.43.
4. Checker gaming. A rule was written to pass the copy guard (window-aware overlap), not to judge the text.
5. Under-scoring of clear references (checked by reading, 2027-01-01):
   - Step 380: future messages 391–392 refer to "the woman from Canada". The introducing message is 77 (scored 3) and the SO in Canada is 102 (scored 2).
   - Step 480: future message 486 refers to the recurring dream; message 115 scored 3. Future message 498 refers to kayaking; message 249 scored 3.
6. Unclear timing. The report gives no minutes and says steps 0–139 were done earlier, before a summary, which cannot be checked.
7. Unsafe repo handling. Uncommitted work was discarded, and old conv-26 files came back through a merge and were removed again.

## What the labeller must do now (cleanup, no new labels)
See `research/PROMPT_DATASET_V4_ROUND9.md` (REJECTED status) and the message sent on 2027-01-01.
