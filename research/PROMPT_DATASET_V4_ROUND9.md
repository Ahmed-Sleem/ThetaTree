# Labeller prompt, round 9 (D67): full rescoring with a 20-message future window

Status: ISSUED 2027-01-01. Replaces every earlier v4 prompt (`PROMPT_DATASET_V4_SPARSE.md`, `..._MANUAL.md`, `..._USEFULNESS.md`). Do not use them.

## 0. Goal (restate it before you start)
For every conversation, at every step t, score how useful each earlier message i (i ≤ t) is for the NEXT 20 messages after step t. The scores are the ground truth for a model that must keep the right old messages in memory. Every score is your own reading of the text. Nothing is computed by a formula.

## 1. Rules you must never break
1. **Branch.** Work only on `arena/8b390d53-thetatree`. Never force-push. Never touch other branches.
2. **No formula, no copying.** Do not use a rule such as "recent is higher", "older is lower", "length", "distance", "topic table". Do not copy the previous step's line. Each step is a new judgment from the text.
3. **Window.** At step t you may read messages 0 to t (the past) and messages t+1 to t+20 (the future window). Never read message t+21 or later while scoring step t.
4. **No leaks.** Do not open `datasets/thetatree-locomo-r/probes.csv`, any LoCoMo question, answer, or evidence field, or any model output. Do not use them to guess a score.
5. **Stop, do not fake.** If something cannot be done, STOP and say so. Never invent a number, a quote, or a line.
6. **Ask by message only when a decision is needed.** Otherwise decide small things yourself and write them in the CHANGELOG.

## 2. Setup (once)
1. `git fetch origin`, then `git checkout arena/8b390d53-thetatree` (if it does not exist: `git checkout -b arena/8b390d53-thetatree origin/main`). Check `git branch --show-current` prints `arena/8b390d53-thetatree`.
2. `git merge --no-edit origin/main`.
3. Remove the old v4 label files in one commit, without force: `git rm -r datasets/thetatree-locomo-r-v4/labels datasets/thetatree-locomo-r-v4/trajectories` then recreate empty `labels/.gitkeep` and `trajectories/.gitkeep`. Commit: `v4 round 9 start: old labels removed (D67)`. Push with `git push origin HEAD:arena/8b390d53-thetatree`.
4. Read: `research/VISION_V4_SPEC.md` §1–§4, and `research/DECISIONS.md` D64–D67. Read this prompt in full before you start.
5. Make a text dump per conversation (you will grep it):
```bash
python3 -c "
import sys; sys.path.insert(0,'.')
from thetatree.locomo import load_locomo_text
d=load_locomo_text('data/locomo/data/locomo10.json')
for k,m in enumerate(d['conv-49']['messages']): print(k, m['speaker'], '|', m['text'])
" > /tmp/conv-49.txt
```
Replace `conv-49` with the conversation name. Check the line count equals the message count for that conversation in `datasets/thetatree-locomo-r/messages.csv`. If not, STOP.

## 3. Order (three conversations, one at a time)
1. **conv-49** (train). Stop after it and report (section 7).
2. **conv-42** (train), only after I confirm conv-49.
3. **conv-48** (test). Do not read any result of the model, and do not change your method for it.

Finish one conversation completely before the next. Do not look ahead at another conversation.

## 4. What you do at each step t
Steps run t = 0 to N−2, where N is the message count. The last message has no future, so it has no step.

For each step t:
1. Read messages t+1 to min(t+20, N−1) from the dump. Read no later message.
2. For each earlier message i from 0 to t, decide a score 0 to 10 for how useful message i is for that future window.
3. Write one line in `datasets/thetatree-locomo-r-v4/labels/<sample>_scores.txt`: the step number, then exactly t+1 scores, separated by spaces, in order i = 0 to t. Example for step 2: `2 0 0 7 3`.

### Score anchors (use these, not your own scale)
- **0**: no message in the future window uses message i, in any way.
- **1–3**: i gives background that a future message might use, but no future message depends on it.
- **4–6**: a future message uses i for a topic, name, detail, or feeling that i introduced.
- **7–9**: a future message needs a fact, name, decision, question or answer from i to be understood or answered.
- **10**: the future window cannot be understood without i, and i is the most needed message of the conversation so far.

Scores are relative to this conversation only. Nothing is normalised across conversations.

### Reasons for strong scores (the quote guard)
For every score of 7 or higher, also write one row in `datasets/thetatree-locomo-r-v4/labels/<sample>_why.csv`, with header exactly:
`step,message_index,score,future_index,quote`
- `future_index` is the message number in the future window that shows the need.
- `quote` is an EXACT copy of at most 15 words from that future message. Copy it from the dump. Do not retype or paraphrase.
Every score of 7 or higher needs exactly one row. No other rows. The checker enforces this.

## 5. Self-checks before you push (run each time)
Run the checker after you write the files for a conversation, and fix every error it prints before you push:
```bash
python3 scripts/check_r_round9.py conv-49
```
It prints PASS or FAIL. It checks:
- line count = N−1, each line "t s0 ... st" with exactly t+1 whole numbers 0 to 10;
- copy guard: most nonzero scores must change when the future window changes. If more than 95% of the nonzero scores repeat the previous step's values, the file is treated as copied or formula-made;
- no single score value above 90% of all scores;
- every score of 7 or higher has exactly one `why` row, with an exact quote (15 words or fewer) from the given future message, inside the window.

Also write `datasets/thetatree-locomo-r-v4/CHANGELOG.md` with: messages, steps done, score counts 0 to 10, number of `why` rows, minutes spent, and any decision you made.

## 6. Hard limits
- Score 0 for all messages is not acceptable without reading the window. If a step's window really shows no use, score 0 for each i, but do it by reading, not by default.
- If one step takes more than about 10 minutes or you fall behind, STOP and report.
- Keep the files in exactly these paths: `datasets/thetatree-locomo-r-v4/labels/conv-49_scores.txt`, `conv-49_why.csv`, and the same for conv-42 and conv-48.

## 7. Report (once per conversation, at the end of it)
Push, then send me: the conversation name, number of steps done, total minutes, number of `why` rows, score distribution (0 to 10 counts), the three worst examples you are unsure about, and any step where you stopped or deviated. Do not send progress messages between steps.
