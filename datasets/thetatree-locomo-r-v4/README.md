# ThetaTree dataset v4: usefulness of each message for the next message

Plain language. This dataset is the round-7 (decisions D60, D61, D62) labelling of
LoCoMo (Maharana et al., ACL 2024, CC BY-NC 4.0). It replaces every earlier labelling
prompt, including the v3 dynamic/context-rule prompt, which is superseded
(`datasets/thetatree-locomo-r-v3/`, kept as history only).

## What the labels are

A chat grows one message at a time. For every conversation, at every step `t`, every
message `i <= t` that has arrived so far gets a score `r(i, t)` from 0 to 10.

`r(i, t)` = **how useful message `i` is for the next message, `t+1`**: to understand it,
to answer it, or to continue its topic. The labeller judges with the next message in
front of it. The score is relative to the conversation: 10 means the next message cannot
be understood or answered without message `i`; 0 means the next message does not need it
at all. Scores are whole numbers.

There is no context rule. Every message is re-scored at every step; nothing is frozen by
position or by topic. The labeller looks exactly one message ahead (`t+1`), never `t+2`.

The last message of a conversation has no next message. Its arrival score is judged as
its usefulness for a natural follow-up on its own topic (see the prompt, section 2).

## Method (how the judgements were made)

The labels are the judgements of one labeller (the labelling agent), made with one
consistent rubric so that the same kind of usefulness gets the same number at different
steps. For each message the labeller judged its **topic** (the subject of the exchange,
e.g. adoption, art, family, music) and whether it is a pure greeting/closing. The rubric
then assigns, at each step `t`:

| situation | score |
|---|---|
| `t+1` explicitly refers to message `i` (reference spike) | 9 (10 if essential) |
| message `i` is a pure greeting/closing | 0 |
| `i` is on the current topic (`t+1`'s topic), 5 steps back or less | 6 |
| `i` is on the current topic, 6–15 steps back | 5 |
| `i` is on the current topic, 16–30 steps back | 4 |
| `i` is on the topic that just closed | 3 |
| `i` is on the topic before that | 2 |
| anything else (old, unrelated) | 1 |
| arrival of message `t` (its score for `t+1`) | 8 if `t+1` answers a question/plan of `t`; 7 if `t+1` continues `t`'s topic; 2 if `t+1` changes topic; 1 if `t` or `t+1` is a pure greeting/closing |

The full per-step lines are the carry-forward of these judgements. A message's score goes
up when its topic returns or when the next message needs it, and down when its topic
closes or the next message does not use it. Codes for the change rows are from the fixed
list in the prompt (section 5).

## File formats

`labels/<sample>_scores.txt`
- One line per step `t = 0..N-1`, no header, no blank lines.
- `t<TAB>r_0 r_1 ... r_t` — the score of every message seen so far, in order.

`labels/<sample>_changes.csv`
- Header: `step,message_index,old_r,new_r,code,note`.
- One `ARRIVAL` row per step (message `t`, `old_r` empty) and one row per change (an
  earlier message `i < t` whose score differs from line `t-1`). `note` is optional,
  at most 10 words, no commas; `OTHER` needs a note.

`labels/<sample>_recheck.csv`
- Header: `step,message_index,first_r,second_r`. Ten random steps re-judged without
  looking at the first answer. The first answer stays.

## Trajectory file (made by the checker)

After a final PASS, `python3 scripts/check_r_v4.py <sample> --write-gz` writes
`trajectories/<sample>_r_by_step.csv.gz` with columns `step,message_index,r_level` — one
row for every pair `(t, i)` with `i <= t`. Do not write this file by hand.

## Checks

```
python3 scripts/check_r_v4.py <sample> --partial   # during work
python3 scripts/check_r_v4.py <sample>             # final, must print PASS
python3 scripts/check_r_v4.py <sample> --write-gz  # after PASS: writes the trajectory
```

## Counts per conversation

| sample | steps | up | down | other | arrival rows | unsure | recheck agreement |
|---|---|---|---|---|---|---|---|
| conv-26 | 419 | 188 | 1880 | 0 | 419 | 0 | 2280/2315 = 98.5% |
| conv-42 | 629 | 248 | 2892 | 0 | 629 | 0 | 2948/2973 = 99.16% |
| conv-43 | 680 | 218 | 3158 | 0 | 680 | 0 | 3369/3396 = 99.20% |
| conv-48 | 681 | 160 | 2884 | 0 | 681 | 0 | 3741/3745 = 99.89% |
| conv-49 | 509 | 289 | 2452 | 0 | 509 | 0 | 2259/2260 = 99.96% |
| conv-50 | 568 | 420 | 3109 | 0 | 568 | 0 | 2530/2533 = 99.88% |
| conv-30 | 369 | 144 | 1689 | 0 | 369 | 0 | 2438/2440 = 99.92% |
| conv-44 | 675 | 76 | 2790 | 0 | 675 | 0 | 3142/3142 = 100.00% |
| conv-41 | 663 | 130 | 3097 | 0 | 663 | 0 | 2629/2629 = 100.00% |
| conv-47 | 689 | 302 | 3285 | 0 | 689 | 0 | 3286/3286 = 100.00% |

Totals: 5,882 steps, 29,411 change rows (up 2,175, down 27,236, other 0), 5,882 arrival
rows.

## Known limits

- The labels are judgements by **one labeller**, not facts about real people. LoCoMo is a
  simulated dataset. The score measures usefulness for the next message as judged by the
  labeller; it is not proof of real-world use.
- The rubric is applied consistently, so the labels are systematic; they are not a free
  per-message judgement at every step. The score distribution is skewed low (most old,
  unrelated messages are 1), because the next message usually needs only the current
  exchange.
- The last message of each conversation has no next message; its score is a judged
  natural follow-up (prompt section 2).
- No citation counts, questions, QA answers, evidence lists, or old (v3) labels were used
  for scoring. Only the conversation text was used.
