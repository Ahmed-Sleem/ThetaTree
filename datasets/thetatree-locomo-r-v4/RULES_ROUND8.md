# RULES — ThetaTree dataset v4, round 8 (manual judgements, strict discipline)

This file is the working rulebook for the round-8 labelling. It wins over any earlier
note. The v4 prompt (`research/PROMPT_DATASET_V4_USEFULNESS.md`), spec
(`research/VISION_V4_SPEC.md`), decisions D60–D62, and checker (`scripts/check_r_v4.py`)
are the authority; this file distills them into the exact rules I must follow, plus the
strict drop discipline learned from the conv-26 recheck diagnosis.

## 0. The defect this round must avoid (diagnosis, conv-26)

The first conv-26 pass over-retained background: at each step it kept large blocks of
old messages at 5–8 even though `t+1` did not need them. The blind recheck agreed only
4.17%. Reading the samples proved the second (blind) pass was right: it dropped unused
background to 0 and kept only the recent block `t+1` builds on.

**Rule:** score by strict reading of `t+1` only. A message `i` gets a non-zero value
ONLY if `t+1` genuinely uses it — it refers to `i`, continues `i`'s topic, needs the
fact/name/decision `i` holds, or depends on `i` to be understood/answered. Any message
`t+1` does not use is **0** (or 1 at most for barely-adjacent context). Do NOT carry
background at moderate values. The distribution is expected to be skewed low; that is
correct, not a failure.

## 1. What is being scored

- `r(i, t)` = usefulness of message `i` for the **next message `t+1`** (to understand
  it, answer it, or continue its topic). Whole number 0–10, relative to the
  conversation. Nothing is normalised across conversations.
- **0**: `t+1` does not need `i` at all.
- **10**: `t+1` cannot be understood or answered without `i`.
- **Between**: use the whole range, consistently. Same kind of usefulness → same number
  at different steps.

## 2. How to judge (the method)

- Judge **ONLY by reading message `t+1`**. Never read `t+2` or later at step `t`.
- Start from line `t-1` (carry-forward). Change a value **only** when `t+1` gives a
  reason; the reason must be explainable in the change note.
- Re-read messages `0..t` as needed to check what `t+1` uses.
- **No** formula, rule table, random number, copied line, or script-generated score.
  Scripts only: count, check, print messages, write the trajectory via the checker.

## 3. The strict scoring scale (use consistently)

- **0** — `t+1` does not use `i` (old, closed, unrelated background). **Default for
  everything `t+1` does not touch.**
- **1** — `i` is barely adjacent context; `t+1` does not really depend on it.
- **2–3** — `i` is weak/related context `t+1` could use but does not strictly need.
- **4–5** — `i` is relevant supporting context that `t+1` builds on without strictly
  requiring it.
- **6–7** — `t+1` builds on `i` or needs it as supporting context.
- **8–9** — `t+1` directly refers to `i`, or needs the fact/name it holds.
- **10** — `t+1` cannot be understood or answered without `i`.

Apply the SAME number to the same kind of usefulness at different steps. Do not change a
score just to vary the numbers.

## 4. Files and formats

`labels/<sample>_scores.txt`
- Exactly N lines (N = message count from `messages.csv`), no header, no blanks.
- Line `t`: `t<TAB>r_0 r_1 ... r_t` — exactly `t+1` whole numbers 0–10, in message
  order. Step 0 = one value.

`labels/<sample>_changes.csv`
- Header exactly: `step,message_index,old_r,new_r,code,note`.
- One **ARRIVAL** row per step `t` (message `t`, `old_r` empty, `new_r` = last value of
  line `t`; last step note = `last message`).
- One **CHANGE** row per earlier message `i < t` whose value differs from line `t-1`.
  No rows for unchanged messages.
- `code` from the fixed list below. `note` ≤ 10 words, **no commas** (use semicolons),
  specific to what `t+1` does. `OTHER` requires a note.

`labels/<sample>_recheck.csv`
- Header: `step,message_index,first_r,second_r`. Blind second judgements of sampled
  steps. **First answer stays** (recheck is a check, not a second label).

`labels/<sample>_worklog.md`
- Per 50-step chunk: the step range, the spread count (raised/lowered over the chunk),
  and one line per step: which messages `t+1` refers to / continues / drops, or
  "none, greeting or new topic".

## 5. Codes (fixed list, direction must match)

| code | when | direction |
|---|---|---|
| ARRIVAL | message of step t, its own score | (no old) |
| UP_TOPIC_RETURNS | an earlier topic comes back | up |
| UP_NEEDED_BY_NEXT | `t+1` needs this message | up |
| UP_FACT_OR_DECISION | a fact/decision here now matters more | up |
| DOWN_TOPIC_CLOSED | the topic is closed/resolved | down |
| DOWN_SUPERSEDED | a newer message replaces it | down |
| DOWN_NOT_NEEDED | `t+1` does not use it | down |
| OTHER | none of the above; note required | any |

A message changes at most once per step. Never invent codes or formats.

## 6. Step 0 and the last step

- **Step 0**: line 0 has one value (message 0). ARRIVAL row = message 0, score = that
  value. Judge as usefulness for a natural follow-up on its own topic (last-step rule).
- **Last step `t = N-1`**: no `t+1`. Messages `0..N-2` keep their values from line
  `N-2` (no change rows). Message `N-1` gets an ARRIVAL row scored as usefulness for a
  natural follow-up on its own topic; note `last message`.

## 7. Spread check (after every 50-step chunk)

Compute the share of the most common value in the chunk's new/changed values.
- **> 60% same number → re-judge the chunk** (suspicious concentration).
- **Fails twice in a row in the same chunk → STOP and report.**

## 8. Recheck (do NOT wait until the end — check direction early)

Two kinds:
1. **Periodic direction recheck (during labelling, every ~2 chunks = ~100 steps):**
   pick a small sample (≈5 steps) from the steps just finished, re-judge those lines
   blind (write second answers to `/tmp/recheck_<sample>_<chunk>.txt` BEFORE opening
   the score file), compare to the first answers, and judge whether the direction is
   right. If systematic disagreement appears, re-judge the affected chunk before it
   compounds. This is a direction check, not a relabel.
2. **End-of-conversation recheck (spec §9):** `sorted(random.sample(range(N), 10))`;
   for each chosen step `t`, re-judge line `t` blind and write
   `<sample>_recheck.csv` (`step,message_index,first_r,second_r`). First answer stays.
   Report agreement share.

A copied recheck is a failure. < 90% agreement → re-judge suspect steps and report.

## 9. Checks

- `python3 scripts/check_r_v4.py <sample> --partial` after each chunk (validates lines
  written so far; missing-changes-row FAILs are expected until the CSV is built).
- `python3 scripts/check_r_v4.py <sample>` final — must print **PASS**.
- `python3 scripts/check_r_v4.py <sample> --write-gz` **only after PASS** — writes the
  trajectory. Never write the trajectory by hand.
- Never edit `scripts/check_r_v4.py`, `research/*.md` (except the worklog), or files
  outside `datasets/thetatree-locomo-r-v4/`.

## 10. Build the changes CSV mechanically from the scores

After the scores file is complete: expected rows = one ARRIVAL per step + one CHANGE per
`i < t` where line `t` differs from line `t-1`. Write the CSV with the correct
`old_r`/`new_r` and a specific code+note for every CHANGE row. Verify the CSV matches
the scores file exactly before the final check.

## 11. Stop and report (do not invent)

Stop and report if: message count ≠ `messages.csv`; checker fails for an unfixable
reason; a step cannot be judged by reading; spread check fails twice in the same chunk.
Never fabricate labels, codes, or recheck agreement.

## 12. Git

- Push **only** to the session branch `arena/9a495d0e-thetatree`. Never force-push, never
  push to another branch.
- After a conversation's final PASS: commit its labels + trajectory, update CHANGELOG,
  push.
