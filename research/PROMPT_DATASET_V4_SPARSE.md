# PROMPT FOR THE LABELLING AGENT: ThetaTree dataset v4, sparse dependency labels (round 8, D64)

Status: CURRENT. Read all of it before you start. It replaces `research/PROMPT_DATASET_V4_MANUAL.md` and the method of `research/PROMPT_DATASET_V4_USEFULNESS.md`. The checker is `scripts/check_r_v4.py` (new version, D64).

## 0. What you do, in one sentence

For each step t, read the next message t+1, find the earlier messages it depends on, and write one row per dependency with a score and two exact quotes. Everything you do not write is 0.

## 0.1 What must NOT happen

- No formulas, tables, default values, copied lines, or scripts that write rows. Scripts are allowed only to print text, search text, count, and run the checker.
- No row you cannot back with two exact quotes. The checker refuses any quote that is not an exact part of the message it cites.
- No filler rows to make a step look busy. A step with no dependency has no rows. That is normal, for example after a greeting.
- Use only `arena/8b390d53-thetatree`. Never work on another branch. Never force-push.

If you cannot judge a step by reading, stop and report the step number and why.

## 1. Setup (once)

```bash
git fetch origin
git checkout arena/8b390d53-thetatree 2>/dev/null || git checkout -b arena/8b390d53-thetatree   # create it once, from this state
git merge --no-edit origin/arena/56d9b377-thetatree     # brings the checker, this prompt, the spec
git branch --show-current                               # must print arena/8b390d53-thetatree
bash scripts/fetch_datasets.sh locomo                   # LoCoMo text into data/locomo/
```

Remove every old v4 label file. They came from a rule table and from the rejected manual round. Do not keep any of them:
```bash
git rm -r datasets/thetatree-locomo-r-v4/labels datasets/thetatree-locomo-r-v4/trajectories
```
Then rewrite `datasets/thetatree-locomo-r-v4/README.md` and `CHANGELOG.md` in the first commit, in plain words. Do not describe any table or any rule.

Read: `research/VISION_V4_SPEC.md` sections 1 to 4, and `research/DECISIONS.md` D60 to D64 (D64 is the method you follow). Do not read `research/RUBRIC_R1.md`, `research/PROMPT_DATASET_R_V3_*.md`, `research/PROMPT_DATASET_V4_DYNAMIC.md`, `research/PROMPT_DATASET_V4_MANUAL.md` (all old).

Make a text dump per conversation (you will grep it; the checker does not read it):
```bash
python3 -c "
import sys; sys.path.insert(0,'.')
from thetatree.locomo import load_locomo_text
d=load_locomo_text('data/locomo/data/locomo10.json')
for k,m in enumerate(d['conv-26']['messages']): print(k, m['speaker'], '|', m['text'])
" > /tmp/conv-26.txt
```
Check the number of lines equals the conv-26 count in `datasets/thetatree-locomo-r/messages.csv`. If not, STOP.

## 2. Conversations and order

conv-26 (419 messages), conv-42 (629), conv-43 (680), conv-48 (681), conv-49 (509), conv-50 (568), conv-30 (369), conv-44 (675), conv-41 (663), conv-47 (689).
Finish one conversation completely before the next. The step range for each is 0 to N-2, where N is the message count. The last message has no next message, so it has no rows.

## 3. The task, per step t (0 to N-2)

1. Read message t+1 from the dump. Do not read t+2 or later.
2. Ask: does message t+1 refer to, name, answer, or continue any EARLIER message i (i <= t)?
   - If no: write nothing for this step. Go to the next step.
   - If yes: find each such message. Use `grep -n -i "word"` on the dump with words from t+1 (names, places, numbers, the key noun, the question) to get candidates. Then read the candidates and decide.
3. For each dependency i, write one row (section 4).

Dependency means: t+1 cannot be fully understood or answered without i, or t+1 directly continues or answers i. Shared topic alone is not enough. "Background that t+1 does not use" is NOT a dependency.

## 4. The row format: `datasets/thetatree-locomo-r-v4/labels/<sample>_refs.csv`

Header, exactly: `step,message_index,score,quote_next,quote_old,code,note`

- `step` = t. `message_index` = i, with 0 <= i <= t.
- `score` = a whole number 1 to 10. 10 = t+1 cannot be understood or answered without i. 7 to 9 = strong dependency (a direct reference, an answer, a name or fact that t+1 needs). 4 to 6 = a dependency t+1 uses in part. 1 to 3 = a weak link that t+1 uses briefly. Use the whole range across the conversation. Same kind of dependency gets the same number.
- `quote_next` = an exact copy of a short piece of message t+1 that shows the dependency (at most 15 words). Copy it from the dump. Do not retype or paraphrase.
- `quote_old` = an exact copy of a short piece of message i that t+1 depends on (at most 15 words). Copy it from the dump.
- `code` = one of:
  - `REFERS_BACK`: t+1 refers explicitly to i
  - `NAMES_FACT`: t+1 uses a name, fact, number or decision from i
  - `ANSWERS`: t+1 answers a question or plan from i
  - `CONTINUES`: t+1 continues the topic of i
  - `OTHER`: anything else. A note is required.
- `note` = optional, at most 12 words, NO commas. Say what t+1 does with i. Do not copy one note onto many rows.

Example (conv-41, real text, step 284):
`284,126,9,I decided to run for office again,I'm running for office again,REFERS_BACK,t+1 says he decided to run again`

Rules:
- Quotes are matched exactly after spaces are normalised. Same words, same punctuation, same case.
- Never put a quote from a message you did not read for this row.
- Keep rows in step order. Do not rewrite finished steps unless you find an error. If you do, fix the row and say so in the changelog.

Write the file in chunks of about 50 steps. Append each chunk with a shell append (never a rewrite of the whole file). After each chunk run:
```bash
python3 scripts/check_r_v4.py conv-26 --partial
```
Fix every error it prints before you go on.

## 5. Recheck (once per conversation, after its last step)

1. Choose 10 random steps in 0..N-2: `python3 -c "import random; print(sorted(random.sample(range(N-1), 10)))"`. Save the list.
2. For each chosen step, redo the dependency list for that step from message t+1 WITHOUT opening your refs file for that step. Write your second answer as rows in `/tmp/recheck_<sample>.txt` (format: `step,message_index,score`). Do this before you look at the refs file.
3. Then write `datasets/thetatree-locomo-r-v4/labels/<sample>_recheck.csv` with header exactly `step,message_index,first_score,second_score`. One row for every (step, i) that either answer scores. Missing means 0.
4. The checker requires agreement of at least 80%, and requires first_score to equal the refs file.

## 6. Final check, trajectory, commit

```bash
python3 scripts/check_r_v4.py <sample>              # must print PASS
python3 scripts/check_r_v4.py <sample> --write-gz   # only after PASS
```
Do not write the trajectory by hand.

After each PASS: update `datasets/thetatree-locomo-r-v4/CHANGELOG.md` (rows, steps with refs, codes, score counts, recheck agreement, PASS) and commit with a clear message. Push only with:
```bash
git push origin HEAD:arena/8b390d53-thetatree
```

## 7. Stop rules

- The message count does not match `messages.csv`: stop.
- The checker fails and you cannot fix the cause: stop.
- A step is too hard to judge by reading: stop and give the step number.
- The checker says "formula" or "spread": stop, re-read the conversation, and rewrite the flagged rows. Do not adjust the checker.

## 8. Report (when all 10 are done, or when you stop)

For each conversation: message count, rows, steps with rows, codes, score counts, recheck agreement, PASS or FAIL, commit id. List every stop and problem. Say clearly if any step was judged without reading the text.
