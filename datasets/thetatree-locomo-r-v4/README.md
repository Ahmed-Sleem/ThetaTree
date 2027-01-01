# ThetaTree dataset v4: usefulness of each message for the next message

Plain language. This dataset is the round-8 labelling of LoCoMo (Maharana et al.,
ACL 2024, CC BY-NC 4.0). It replaces the round-7 (rule-based) v4 labels, which the
user rejected: the earlier labels came from a fixed topic/distance table, not from
reading. The labels in this folder are **manual judgements made by reading**, one
step at a time. It supersedes every earlier labelling prompt; v3 is history only
(`datasets/thetatree-locomo-r-v3/`, never edited).

## What the labels are

A chat grows one message at a time. For every conversation, at every step `t`, every
message `i <= t` that has arrived so far gets a score `r(i, t)` from 0 to 10.

`r(i, t)` = **how useful message `i` is for the next message, `t+1`**: to understand
it, to answer it, or to continue its topic. The labeller read message `t+1` first,
then scored every earlier message against it. The score is relative to the
conversation: 10 means the next message cannot be understood or answered without
message `i`; 0 means the next message does not need it at all. Whole numbers.

There is no context rule. Every message is re-scored at every step; nothing is
frozen by position or by topic. The labeller looked exactly one message ahead
(`t+1`), never `t+2`.

The last message of a conversation has no next message. Its arrival score is a
manual judgement of its usefulness for a natural follow-up on its own topic. The
last line of the scores file keeps the values of the previous line.

## Method (how the judgements were made)

The labels are the judgements of one labeller (the labelling agent), made by reading
the conversation text only — no citation counts, no questions, no QA answers, no
evidence lists, no old labels, no formula, no rule table. For each step `t`, the
labeller read message `t+1`, then re-read messages `0..t` as needed and wrote the
score of every one of them. Starting from the previous line (carry-forward), a
value changed only when message `t+1` gave a reason (it refers to the message, it
needs the fact or name it holds, its topic is continued, or its topic is dropped or
superseded).

Codes for the change rows are from the fixed list in the prompt: `ARRIVAL`,
`UP_TOPIC_RETURNS`, `UP_NEEDED_BY_NEXT`, `UP_FACT_OR_DECISION`, `DOWN_TOPIC_CLOSED`,
`DOWN_SUPERSEDED`, `DOWN_NOT_NEEDED`, `OTHER`.

## File formats

`labels/<sample>_scores.txt`
- One line per step `t = 0..N-1`, no header, no blank lines.
- `t<TAB>r_0 r_1 ... r_t` — the score of every message seen so far, in order.

`labels/<sample>_changes.csv`
- Header: `step,message_index,old_r,new_r,code,note`.
- One `ARRIVAL` row per step (message `t`, `old_r` empty, score = last value of
  line `t`; the last step's note is `last message`) and one row per change (an
  earlier message `i < t` whose score differs from line `t-1`). No rows for
  unchanged messages. `note` is at most 10 words, no commas, specific to the
  message (what message `t+1` does); `OTHER` needs a note.

`labels/<sample>_recheck.csv`
- Header: `step,message_index,first_r,second_r`. Ten random steps re-judged from
  message `t+1` without looking at the first answer. The first answer stays.

`labels/<sample>_worklog.md`
- Proof of reading: for each 50-step chunk the step range, the spread count, and
  one line per step saying which messages `t+1` refers to, continues or drops.

## Trajectory file (made by the checker)

After a final PASS, `python3 scripts/check_r_v4.py <sample> --write-gz` writes
`trajectories/<sample>_r_by_step.csv.gz` with columns `step,message_index,r_level` —
one row for every pair `(t, i)` with `i <= t`. Do not write this file by hand.

## Checks

```
python3 scripts/check_r_v4.py <sample> --partial   # during work
python3 scripts/check_r_v4.py <sample>             # final, must print PASS
python3 scripts/check_r_v4.py <sample> --write-gz  # after PASS: writes the trajectory
```

## Counts per conversation

| sample | steps | up | down | other | arrival rows | recheck agreement |
|---|---|---|---|---|---|---|
| conv-26 | 419 | 397 | 596 | 0 | 419 | 100.00% |
| conv-42 | 629 | 259 | 749 | 0 | 629 | 98.84% |
| conv-43 | 680 | 502 | 689 | 0 | 680 | 99.48% |
| conv-48 | 681 | 496 | 690 | 0 | 681 | 99.50% |
| conv-49 | 509 | 299 | 524 | 0 | 509 | 100.00% |
| conv-50 | 568 | 404 | 619 | 0 | 568 | 100.00% |
| conv-44 | 675 | 221 | 1067 | 0 | 675 | 99.80% |
| conv-41 | 663 | 538 | 721 | 0 | 663 | 99.97% |
| conv-47 | 689 | 592 | 735 | 0 | 689 | 100.00% |
| conv-30 | 369 | 242 | 410 | 0 | 369 | 100.00% |

(Rows are added as each conversation finishes; see CHANGELOG.md for the details.)

## Known limits

- The labels are judgements by **one labeller**, not facts about real people. LoCoMo
  is a simulated dataset. The score measures usefulness for the next message as
  judged by reading; it is not proof of real-world use.
- The judgements are systematic but manual: the same kind of usefulness is scored
  the same way at different steps, by reading, not by a rule. The distribution is
  skewed low (most old, unrelated messages are 0 or 1), because the next message
  usually needs only the current exchange.
- The last message of each conversation has no next message; its score is a judged
  natural follow-up on its own topic.
- Only the conversation text was used for scoring. No citation counts, questions,
  QA answers, evidence lists, or old (v3) labels were used.
