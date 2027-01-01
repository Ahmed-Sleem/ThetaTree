> **SUPERSEDED (D64).** The per-step full-line method and the carry-forward rule are replaced by `research/PROMPT_DATASET_V4_SPARSE.md`. Do not follow this file. Kept for history.

# PROMPT FOR THE LABELLING AGENT: ThetaTree dataset v4 (usefulness of messages for the next message)

Status: CURRENT (round 7, decisions D60 and D61 and D62). It replaces every earlier labelling prompt, including the v3 prompt (dynamic, context rule), which is superseded. Do not follow the old prompts, the old rubric, or the old labels.

## 0. Read first: what changed, and an apology

We stopped you in the middle of the previous dataset. We are sorry for the interruption and for the extra work. The previous dataset (v3) is NOT the new design and is kept in the repo for history only. You start again, with the rules below.

What changed:
1. **There is no "context rule".** Every step, you score ALL earlier messages again, not only the last 20 and not only topics you keep open. Nothing is frozen by position or by topic.
2. **You look ONE message ahead.** At step t you can read message t+1 (the next message). You never read message t+2 or later at step t.
3. **The score means usefulness for that next message.** r(i, t) = how useful message i is for the next message (t+1): to understand it, to answer it, or to continue its topic. You judge with the next message in front of you. Our labels are the ground truth for this project.
4. **Every message has a score at every step.** At each step you write the score of EVERY message seen so far. A message's score can go up, go down, or stay the same, with a code.
5. **Scores are whole numbers 0 to 10**, relative to the conversation. Inside one conversation, use the whole range consistently.
6. **No citation counts, no questions, no QA answers, no evidence lists, no old labels** are used for scoring. Judge from the conversation text only.

If any old instruction conflicts with this section, this section wins.

## 1. Setup (once)

Your branch is `arena/8b390d53-thetatree`. Use only that branch. Never push to any other branch. Never force-push. Do not change any file under `datasets/thetatree-locomo-r-v3/` (old, removed from the repo; do not recreate it).

From `/home/user/ThetaTree`:
```bash
git fetch origin
git branch --show-current                  # must print arena/8b390d53-thetatree
git merge --no-edit origin/main
git merge --no-edit origin/arena/56d9b377-thetatree   # brings the v4 prompt, checker and spec
ls research/VISION_V4_SPEC.md research/PROMPT_DATASET_V4_USEFULNESS.md scripts/check_r_v4.py datasets/thetatree-locomo-r/messages.csv
bash scripts/fetch_datasets.sh locomo      # creates data/locomo/data/locomo10.json (LoCoMo text)
```
If a merge conflict appears in a file you wrote, keep BOTH versions and report it. Do not delete your own files. If a required file is missing, stop and report (section 11).

Read `research/VISION_V4_SPEC.md` sections 1 to 4 before you start (definitions and the protocol). Do not use `research/RUBRIC_R1.md` (old scale). Do not use `research/PROMPT_DATASET_R_V3_*.md` or `research/PROMPT_DATASET_V4_DYNAMIC.md` (superseded).

Message order: the messages of each conversation, in order, are in `datasets/thetatree-locomo-r/messages.csv` (column `msg_index`, `dia_id`). Message index 0 is the first message. To print a conversation's messages in order with the LoCoMo text:
```bash
python3 -c "
import sys; sys.path.insert(0,'.')
from thetatree.locomo import load_locomo_text
d=load_locomo_text('data/locomo/data/locomo10.json')
for k,m in enumerate(d['conv-26']['messages']): print(k, m['dia_id'], m['speaker'], m['text'])
"
```
Check the count matches `messages.csv` for that conversation. If it does not, stop and report.

## 2. The job, step by step

Conversations are separate. Do them one at a time, in this order:
conv-26 (419 steps), conv-42 (629), conv-43 (680), conv-48 (681), conv-49 (509), conv-50 (568), conv-30 (369), conv-44 (675), conv-41 (663), conv-47 (689).
The step counts are the number of messages N. Steps run from 0 to N-1.

**Step t (for t = 0 to N-2)**:
1. Read message t+1 (the next message). Do not read message t+2 or later.
2. Read messages 0..t again if you need them.
3. Write the LINE for step t in `<sample>_scores.txt`: the score of every message i = 0..t, in order (section 4). This line is your judgement of usefulness for message t+1, for every message seen so far, including message t itself.
4. Write the ARRIVAL row for message t in `<sample>_changes.csv` (section 5). Its score is the last value of line t.
5. For every earlier message i < t whose score in line t differs from its score in line t-1, write one CHANGE row (section 5). Scores that stay the same are NOT written as rows (line t still has the value).

**Last step (t = N-1)**: there is no next message. Write line N-1 with:
- every message i = 0..N-2 keeps its score from line N-2 (no change rows for them);
- message N-1 gets an ARRIVAL row. Its score: judge how useful it is for a natural follow-up on its own topic, using the same 0 to 10 scale. Write the code ARRIVAL and the note `last message`.

**Step 0**: line 0 has one value (message 0). Its ARRIVAL row is message 0 with score line0. It has no next message, so use the last-step rule above for message 0.

## 3. What the score means

r(i, t) is a whole number from 0 to 10:
- **0**: message t+1 does not need message i at all. Message i has no use for the next message.
- **10**: message t+1 cannot be understood or answered without message i (for example, it refers to a plan, a name or a fact that only message i gives).
- **Between**: use the whole range. Higher = more useful for the next message. Keep your scale consistent across the conversation: the same kind of usefulness gets the same number at different steps.

Guidance (technical, for consistency):
- A greeting or thanks: 0 or 1 for all earlier messages, unless the next message refers to it.
- An earlier message that the next message refers to, names or continues: high (7 to 10).
- A topic that the next message brings back after a gap: go up, with code UP_TOPIC_RETURNS.
- A topic that the next message closes or drops: go down, with code DOWN_TOPIC_CLOSED.
- An earlier message replaced by a newer, correct one: go down, with code DOWN_SUPERSEDED.
- The next message does not use an earlier message that you had scored high: go down, with code DOWN_NOT_NEEDED.
- A fact or decision that becomes more important because of the next message: go up, with code UP_FACT_OR_DECISION.
- An earlier message that the next message needs directly: go up, with code UP_NEEDED_BY_NEXT.
- Use the full range over time. A message can go up and down several times. Each change is a new code.

Do not change a score just to vary the numbers. Change it only for a reason the next message gives you.

## 4. The score file: `datasets/thetatree-locomo-r-v4/labels/<sample>_scores.txt`

- One line per step, in order, from step 0 to step N-1. No blank lines, no header.
- Line format: the step number, then ONE TAB character, then the scores separated by single spaces.
  Example, line 2 (three messages): `2<TAB>2 3 7`
- Line t has exactly t+1 values, all whole numbers 0 to 10: the scores of message 0, message 1, ..., message t, in that order.
- The file has exactly N lines at the end.
- Write the file in chunks of about 50 lines: append each chunk with a shell append, then check with `--partial` (section 8). Do not rewrite finished lines unless you find an error; if you do, record the change in the changes file too.

## 5. The change file: `datasets/thetatree-locomo-r-v4/labels/<sample>_changes.csv`

- Header line (exactly): `step,message_index,old_r,new_r,code,note`
- One row per ARRIVAL (one per step) and one row per CHANGE (a message i < t whose score differs from line t-1).
- `step` = t. `message_index` = i. `old_r` = the score in line t-1 (empty for ARRIVAL). `new_r` = the score in line t.
- `code` must be one of the codes below. `note` is optional, at most 10 words, and REQUIRED for OTHER. No commas in the note (use a semicolon).

Codes (fixed list, use only these):

| code | use it when | direction |
|---|---|---|
| ARRIVAL | the message of step t, its own score at step t | (no old score) |
| UP_TOPIC_RETURNS | an earlier topic comes back | up (new > old) |
| UP_NEEDED_BY_NEXT | the next message needs this message | up (new > old) |
| UP_FACT_OR_DECISION | a fact or decision here now matters more | up (new > old) |
| DOWN_TOPIC_CLOSED | the topic is closed or resolved | down (new < old) |
| DOWN_SUPERSEDED | a newer message replaces it | down (new < old) |
| DOWN_NOT_NEEDED | the next message does not use it | down (new < old) |
| OTHER | none of the above; note required, at most 10 words | any direction |

Rules: a change row's direction must match the code (checked). A message changes at most once per step. Do not write rows for messages that did not change.

Example (plain): conv starts with message 0 "my sister's wedding is in June." Line 0 gives it 6 (ARRIVAL). At step 40, the next message is "still thinking about my sister's wedding." Message 0 goes UP from 4 to 9 at step 40 with UP_TOPIC_RETURNS. At step 41, the next message says the wedding is cancelled: message 0 goes DOWN from 9 to 3 with DOWN_TOPIC_CLOSED, note "wedding cancelled".

## 6. Uncertainty and consistency

- If you are unsure, pick the closest score and write `unsure` in the note of that row (ARRIVAL or change). Keep going. Do not stop.
- Be consistent with your own earlier lines. Re-read earlier messages when a topic returns.
- Do not look at later messages than t+1 at step t. The check cannot see this, so it is your duty.

## 7. The trajectory file (made by the checker, not by you)

After a PASS (section 8) the checker writes `datasets/thetatree-locomo-r-v4/trajectories/<sample>_r_by_step.csv.gz` with columns `step,message_index,r_level` for every pair (step t, message i <= t). Do not write this file by hand.

## 8. Checks (must pass before you report)

Run from `/home/user/ThetaTree`:
```bash
python3 scripts/check_r_v4.py conv-26 --partial     # during work: lines so far
python3 scripts/check_r_v4.py conv-26               # final: all N lines and rows
python3 scripts/check_r_v4.py conv-26 --write-gz    # only after a final PASS: writes the trajectory
```
The checker verifies: N lines, line t has t+1 values in 0..10, changes match the score differences exactly, codes are valid, directions match codes, OTHER has a note, notes are at most 10 words, change rows only for earlier messages.
If it prints FAIL, fix the files and run it again. Do not report a conversation until its final check prints PASS.

## 9. Recheck (quality)

For each conversation, pick 10 random steps (use `python3 -c "import random; print(sorted(random.sample(range(N), 10)))"`). For each chosen step t, re-judge line t's scores for messages 0..t WITHOUT looking at your first answer. Write `datasets/thetatree-locomo-r-v4/labels/<sample>_recheck.csv` with header `step,message_index,first_r,second_r`, one row per message i <= t at each chosen step. Report the agreement share (equal values / all rows) per conversation. This is a check, not a second label: the first answer stays.

## 10. Folders, README, CHANGELOG, git

Create:
- `datasets/thetatree-locomo-r-v4/labels/` (scores, changes, recheck files)
- `datasets/thetatree-locomo-r-v4/trajectories/` (written by the checker)
- `datasets/thetatree-locomo-r-v4/README.md`: in plain words: what the labels are (usefulness of each message for the next message, every step, 0 to 10, relative to the conversation), the file formats, how the trajectory is made, counts per conversation (steps, up, down, other changes, arrival rows, unsure notes), recheck agreement, known limits (one labeller; LoCoMo is a simulated dataset; the labels are judgements, not facts about real people; the last message of each conversation has no next message, see section 2).
- `datasets/thetatree-locomo-r-v4/CHANGELOG.md`: one entry per conversation finished, with date and counts.

Also update `datasets/VERSIONS.md`: add a row for `thetatree-locomo-r-v4/` (v4, usefulness, in progress). Do not edit the v3 row except its status (`superseded, history only`).

Git, per conversation after its final PASS:
```bash
git add datasets/thetatree-locomo-r-v4/labels/<sample>_scores.txt datasets/thetatree-locomo-r-v4/labels/<sample>_changes.csv datasets/thetatree-locomo-r-v4/labels/<sample>_recheck.csv datasets/thetatree-locomo-r-v4/trajectories/<sample>_r_by_step.csv.gz
git commit -m "v4 labels <sample>: N steps, PASS"
git push origin HEAD:arena/8b390d53-thetatree
```
Commit the README and CHANGELOG with the first conversation. Do not commit the LoCoMo data (`data/` is ignored). Never push to another branch. Never force-push.

## 11. Stop and report (do not invent)

Stop and report (do not guess) if: a required file is missing; the message count differs from `messages.csv`; the checker keeps failing for a reason you cannot fix; or a code you need is not in the list. Do not invent new codes or new file formats.

## 12. Report (when all ten conversations are done)

Write a short report: for each conversation, N, number of changes by code, number of OTHER rows, unsure count, recheck agreement, PASS or FAIL, and the commit id. List any stop or problem.

## 13. Limits to keep in mind

The labels are judgements by one labeller, not facts about real people. LoCoMo is a simulated dataset. The score measures usefulness for the next message as you judge it; it is not proof of real-world use.
