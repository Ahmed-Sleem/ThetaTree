> **SUPERSEDED by D67 (2027-01-01):** the formula in this note is withdrawn. The target is the labeller typed score from full rescoring (D66/D67). This file is kept as history.

# R framing (v4): LOCKED FORM, parameters still open

Date: 2027-01-01. Status: LOCKED. The form and all four parameters are decided by the user (see §6). Nothing here changes the approved model (D63) or the sparse labelling method (D64). Background and sources: `research/R_FRAMING_RESEARCH_2027-01-01.md`.

## 1. Goal (restated)
Reduce forgetting. When a later message needs something that has left the context window, the retriever should already hold it. R is the score that tells the retriever what to keep.

## 2. The locked form
For message i at step t (i ≤ t):

  R(i, t) = the largest value of [ grade(i, j) × discount(j − t) ]
            over every later message j > t that depends on i,
            counting only those j where i is outside the window at j.

- **grade(i, j)**: 0 to 10, how important message i is for message j. This is the score on the D64 row "message j depends on message i". Whole number, relative to the conversation.
- **depends on**: the D64 rule. Message j needs message i to be read correctly. Judged from the text of j, with two exact quotes.
- **outside the window at j**: j − i > W, where W is the context window size in messages (open, §6).
- **discount(d)**: weight for a use d messages after step t (open, §6).
- **Query-free**: R never uses a question. It uses only the messages, so it can be computed at write time, as the spec requires (§4 of the spec, and D63).
- **Relative**: inside one conversation, 0 to 10, as in spec §2.

## 3. Why this form (and not the alternatives)
- The user's proposal, "the probability that message i becomes important at t+1", is the special case where the only use counted is j = t+1 and the window is ignored. It is kept as the one-step term inside the form. It is not the whole target: at t+1 the message is almost always still in the window, so it does not measure forgetting.
- "Becomes important" is ambiguous (a change or a level). The form uses the level: how important the message is for each later use. A change is derived from the levels over steps, if ever needed.
- Surprise (KL) is not the target. It measures how unexpected a message is, not whether it is needed. It may be an input feature later.
- MMR (redundancy with what is already kept) is not part of R. It belongs to the selection step under budget K, which is the retrieval test (spec §11).
- Similarity to a question is excluded. It needs the future query at write time, which inflates results (arXiv 2606.12945).

## 4. Key property: the D64 rows already contain every use
A D64 row at step j−1 says "message j depends on message i". So all uses of message i across the conversation are already in the D64 files. R can be computed from those rows by a fixed formula, with no new labelling pass. This is why the form fits the approved method.

## 5. Known risks (must be reported, not hidden)
1. **Current labels are mostly one-step.** In conv-26 (recheck of the labeller's file, 2027-01-01), 413 of 421 rows link a message to the one just before it (index = step). Only 8 rows reach back further. Under this form, most R values would be near zero for any W ≥ 2. So the current labels cannot test forgetting. The labeller must be asked to judge long-range dependencies explicitly.
2. **Evidence ages are not question times.** `datasets/thetatree-locomo-r/probes.csv` gives evidence ages measured from the end of the conversation, not from each question's position. The forgetting distance for real questions is therefore NOT measured yet. We need the position of each question in the conversation before we can check W.
3. **Labeller load.** A full forward check for every message is large. D64 already does one step per message, and the form reuses those rows, so no extra pass is needed. The risk is the labeller missing long-range links, which is the same drift as item 1.
4. **Scarce queries.** LoCoMo gives about 200 questions per conversation. They are used only for the retrieval test, not for training R.
5. **Not verified as novel.** The combination (write-time, query-free, window-aware, discounted, graded by labeller) was not found in the search. It is not claimed as novel until a targeted search is done.

## 6. Parameters
- **W = 20 messages** (DECIDED by user, 2027-01-01).
- **grade scale = graded 0 to 10** (DECIDED by user).
- **Labeller**: PAUSED. On restart, conv-26 must be redone with the long-range instruction (DECIDED by user).
- **discount(d)** = (1 − d/20)² for 1 ≤ d ≤ 20, else 0, where d = j − t = steps from now until the use (DECIDED by user, 2027-01-01). The weight rises as the use gets closer, so R grows as step t approaches a future use.
- Combination: R takes the maximum over uses, so R stays in 0 to 10. (A sum could exceed 10; not chosen.)

## 7. Done means (contract for this framing)
- R is computed from the D64 rows by one fixed script, with the parameters W = 20 and the quadratic 20-step discount in a config file.
- Unit tests: a use inside the window gives 0; a use outside gives grade × discount; R is never larger for an older message with the same uses; no question is read.
- The labeller's conv-26 file contains long-range links where the text needs them, checked by the checker and by a reviewer reading at least 20 steps against the text.
- Report: how many messages have R > 0 at each W, and the share of uses that are out of the window. Numbers only, no charts.

## 8. What is not part of this step
- The model training, the retrieval test (spec §11), and any claim of real-world reuse.
