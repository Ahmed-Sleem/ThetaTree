# Smaller labelling method (proposal, 2027-01-01). Not decided.

## Goal (unchanged)
For each conversation and each step t, a ground-truth value R(i,t), 0 to 10: how much earlier message i will be needed by later messages, given that the retriever must keep it once it has left the window (W = 20). The model is trained and tested on these values (spec §4 to §10).

## Why the last method failed
Full rescoring asks for about 129,000 judgments per conversation. Nobody can read that honestly, so the labeller used scripts. Any method that needs that many judgments will fail the same way.

## Proposal: reference rows, verified by reading
Unit of work: one later message j at a time. Read message j and look back for the earlier messages it refers to. Write one row per real reference:
  j, i, score (1 to 10, how much j needs i), code, quote_j (exact, <= 15 words, from j), quote_i (exact, <= 15 words, from i).
- About 1 to 2 rows per message. About 500 to 1,000 rows per conversation, against 129,000 judgments.
- Each row is checked by a script: i < j, both quotes are exact parts of their messages, codes and scores are valid, no duplicate rows.
- The row set is the only labeller output. R(i,t) is then computed from the rows by one fixed formula: max over rows (j, i) with j > t and j - i > W of score/10 x (1 - (j - t)/20)^2 for 1 <= j - t <= 20, else 0. Same form as D65, which the user withdrew in D67, so it needs the user's approval again.

## Guards against failure (the "no room to make mistakes" part)
1. Quotes are exact and the checker refuses anything else. No generated quotes (the conv-49 failure).
2. Reviewer sampling, done by the assistant by reading, not by the labeller: each conversation, 30 random messages j. For each one, the assistant writes the references from the text alone first, then compares with the labeller's rows. Report recall (share of my references found) and precision (share of the labeller's rows I agree with). Pass only if both reach an agreed threshold (proposal: recall >= 0.85, precision >= 0.85). A failed sample sends the conversation back.
3. One-step bias check: share of rows with j - i = 1. High values (the conv-26 failure was 98%) mean the labeller is only linking neighbours. Report it.
4. Under-scoring check: the assistant reads every row with score >= 7 and confirms it, and any clear reference scored below 7 is a recorded error.
5. Stop rule: any failed sample stops the run; the labeller does not continue until the cause is named and fixed.

## Size and cost
Train conv-49 and conv-42, test conv-48 (unchanged split, D69). About 1,500 to 3,000 rows in total, and about 90 reviewer samples of 30 messages over the three conversations.

## What this does not fix
- Missed references (recall) are caught only by sampling, so some errors remain. The report must give the measured recall and precision.
- The distance-to-question problem (evidence ages, spec §11) remains a stated limit.
- Pass rule (D69, 0.10 over the best control on test Spearman) still applies to the R values computed this way.

## Alternatives
A. Full manual scoring of a sample of steps only (for example 40 steps per conversation), with the same sampling checks. Fewer steps, so less coverage of the trajectory. About 10,000 judgments per conversation: still too many for a reliable reading.
B. Keep typed rescoring but on very short conversations (for example the first 150 messages). About 11,000 judgments, covers every step, but changes the test data and the dataset size.

## Decision needed
Option: reference rows with the formula (recommended), or A, or B. The formula must be approved again by the user if option 1 is chosen.
