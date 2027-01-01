> **SUPERSEDED (D64).** Replaced by `research/PROMPT_DATASET_V4_SPARSE.md`. Do not follow this file.

# PROMPT FOR THE LABELLING AGENT: ThetaTree dataset v4, MANUAL judgements (round 8, replaces the method in PROMPT_DATASET_V4_USEFULNESS.md)

Status: CURRENT. Read all of this before you start. It replaces the method of `research/PROMPT_DATASET_V4_USEFULNESS.md` (sections 2 to 5). The format, the codes and the checker in that file still apply.

## 0. Why you are doing this again, and what must NOT happen

The previous v4 labels (already on `main`, from PR #11) are REJECTED. They were produced by a fixed rule table (topic tags and distance), not by reading. The user rejected them. You must not reuse them, copy them, or write a new rule table.

Things that count as failure, and that the user will check:
1. Any score that came from a formula, a table, a random number, a copied line, or a script. Scripts are allowed only to count, check, print messages, and write the trajectory with the checker.
2. A score file where most values are the same number (see section 3, the spread check).
3. Notes that repeat the same text for many rows, or that do not say what the next message does.
4. A recheck that is a copy of the first answer.
5. Changing a conversation's labels after a PASS without rerunning the checker.
6. Working on any branch other than `arena/8b390d53-thetatree`, or force-pushing.

If you cannot judge a whole conversation by reading, STOP and report. Do not finish it with rules. A partial, honest result is better than a complete fake one.

## 1. Setup (do this once)

```bash
git fetch origin
git checkout arena/8b390d53-thetatree          # the only branch you use
git merge --no-edit origin/arena/56d9b377-thetatree   # brings the checker, the spec and the clean repo
git branch --show-current                      # must print arena/8b390d53-thetatree
bash scripts/fetch_datasets.sh locomo          # LoCoMo text into data/locomo/
```

Then delete the old v4 labels, which are rule-based and rejected:
```bash
git rm -r datasets/thetatree-locomo-r-v4/labels datasets/thetatree-locomo-r-v4/trajectories
```
Rewrite `datasets/thetatree-locomo-r-v4/README.md` and `CHANGELOG.md` at the first commit (section 8). Do not keep the old README text about "a rubric" or "a table".

Read first: `research/VISION_V4_SPEC.md` sections 1 to 4, and `research/DECISIONS.md` D60 to D62. Do not read `research/RUBRIC_R1.md`, `research/PROMPT_DATASET_R_V3_*.md` or `research/PROMPT_DATASET_V4_DYNAMIC.md` (old, superseded).

Print the messages of a conversation in order (this is the only text source):
```bash
python3 -c "
import sys; sys.path.insert(0,'.')
from thetatree.locomo import load_locomo_text
d=load_locomo_text('data/locomo/data/locomo10.json')
for k,m in enumerate(d['conv-26']['messages']): print(k, m['dia_id'], m['speaker'], m['text'])
"
```
Check that the count equals the `conv-26` rows in `datasets/thetatree-locomo-r/messages.csv`. If not, STOP and report.

## 2. The task: one step at a time, by reading

Conversations, in this order: conv-26 (419 steps), conv-42 (629), conv-43 (680), conv-48 (681), conv-49 (509), conv-50 (568), conv-30 (369), conv-44 (675), conv-41 (663), conv-47 (689). Do one conversation completely before the next. Steps run from 0 to N-1, where N is the count above.

For each step t from 0 to N-2:
1. READ message t+1 with your own eyes. Do not read t+2 or later.
2. Read messages 0..t again as needed.
3. Write LINE t in `<sample>_scores.txt`: the score of EVERY message i = 0..t. Start from line t-1 (carry forward) and change a value ONLY when message t+1 gives you a reason. Each change must be a judgement you can explain in the note.
4. Write the ARRIVAL row for message t in `<sample>_changes.csv`. Its score is the last value of line t.
5. For each earlier message i < t whose value in line t differs from line t-1, write one CHANGE row.
6. In the work log (section 7), write one line for step t: the message indexes that message t+1 refers to, names, continues or drops. If it refers to nothing old, write "none, greeting or new topic".

Last step (t = N-1): lines keep the values of line N-2 for messages 0..N-2. Message N-1 gets an ARRIVAL row. Its score: judge how useful it is for a natural follow-up on its own topic. Note `last message`.
Step 0: line 0 has one value. Its ARRIVAL row is message 0, with the score of line 0. Use the last-step rule for it.

## 3. What the score means (0 to 10, whole numbers, relative to the conversation)

- 0: message t+1 does not need message i at all.
- 10: message t+1 cannot be understood or answered without message i (it refers to a plan, a name or a fact that only message i gives).
- Between: higher = more useful for the next message. Use the whole range.

Consistency: the same kind of usefulness gets the same number at different steps.

Spread check (mandatory): after each chunk of 50 steps, count the values you wrote in that chunk. If more than 60% of them are the same number, you are not using the scale. Re-judge that chunk. Do not move on.

Codes for change rows (from the checker): UP_TOPIC_RETURNS, UP_NEEDED_BY_NEXT, UP_FACT_OR_DECISION, DOWN_TOPIC_CLOSED, DOWN_SUPERSEDED, DOWN_NOT_NEEDED, OTHER (note required), ARRIVAL.

## 4. Files

- `datasets/thetatree-locomo-r-v4/labels/<sample>_scores.txt`: one line per step, `t<TAB>r_0 r_1 ... r_t`. No header, no blank lines. Exactly N lines at the end.
- `datasets/thetatree-locomo-r-v4/labels/<sample>_changes.csv`: header exactly `step,message_index,old_r,new_r,code,note`. One ARRIVAL row per step, one CHANGE row per change. `note`: at most 10 words, no commas, and specific to the message (say what message t+1 does, for example "t+1 asks where the trip was"). Never copy one note onto many rows. `OTHER` needs a note.
- `datasets/thetatree-locomo-r-v4/labels/<sample>_recheck.csv` (section 6).
- `datasets/thetatree-locomo-r-v4/labels/<sample>_worklog.md` (section 7).

Write the score file in chunks of about 50 lines: append each chunk, then run the partial check:
```bash
python3 scripts/check_r_v4.py conv-26 --partial
```

## 5. Writing rules

- Append chunks with a shell append. Do not rewrite finished lines. If you find an error in an old line, fix it and write a CHANGE row for the fix, with a note.
- Do not generate lines with any program. You may print text and counts, and you may run the checker.
- No row for a message that did not change.
- Keep the file's history honest: never delete a row to make the check pass. Fix the cause.

## 6. Recheck (quality), once per conversation, after its last line

1. Choose 10 random steps: `python3 -c "import random; print(sorted(random.sample(range(N), 10)))"`. Save the list.
2. For each chosen step t, re-judge line t for messages 0..t from message t+1 WITHOUT opening your first line t. Write your second answer to `/tmp/recheck_<sample>.txt` in a separate session step, before you look at the score file.
3. Only then compare, and write `labels/<sample>_recheck.csv` with header `step,message_index,first_r,second_r`, one row per message i <= t.
4. Report the agreement. A second answer that is a copy of the first is a failure. If agreement is below 90%, re-judge that conversation's suspect steps and report it.

## 7. Work log (proof of reading)

`labels/<sample>_worklog.md`: for every 50-step chunk, the step range, the spread count (section 3), and for each step the line from section 2 step 6. Keep it short. The user reads it to check that you read.

## 8. Checks, trajectory, and the commit

```bash
python3 scripts/check_r_v4.py <sample>              # final: must print PASS
python3 scripts/check_r_v4.py <sample> --write-gz   # only after PASS: writes trajectories/<sample>_r_by_step.csv.gz
```
Do not write the trajectory file by hand.

After each conversation's PASS: update `datasets/thetatree-locomo-r-v4/CHANGELOG.md` (steps, up, down, other, arrival rows, recheck agreement, spread stops, PASS) and commit with a clear message. Push ONLY with:
```bash
git push origin HEAD:arena/8b390d53-thetatree
```
Never force-push. Never push to another branch. Do not edit `scripts/check_r_v4.py`, `research/*.md` (except your own worklog), or any file outside `datasets/thetatree-locomo-r-v4/`.

Rewrite `datasets/thetatree-locomo-r-v4/README.md` plainly: what the labels are, that they are manual judgements by reading message t+1, the file formats, the trajectory method (checker, carry-forward), counts per conversation. Do not describe any rule table.

## 9. Stop rules

- Message count mismatch with messages.csv: stop.
- Checker fails and you cannot fix the cause: stop.
- You cannot judge a step by reading: stop and say which step and why.
- Spread check fails twice in a row for the same chunk: stop and report.

## 10. Report (when all 10 are done, or when you stop)

For each conversation: N, changes by code, OTHER count, spread stops, recheck agreement, PASS or FAIL, commit id. List every stop and problem. Say clearly if any conversation was judged by a method other than reading.
