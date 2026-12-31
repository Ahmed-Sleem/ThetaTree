# ThetaTree r-labels for LoCoMo (v1.0)

Per-message labels for the 10 conversations of **LoCoMo** (Maharana et al., ACL 2024), used to test
ThetaTree: an agent-memory method that stores messages as points on a sphere (angle = topic,
radius = how much a message is needed later).

This dataset contains **derived labels only**. It contains no LoCoMo message text and no question text.
To use it, fetch the original LoCoMo data (see *Rebuild*).

## Licence and attribution (read first)

- **The original LoCoMo data is licensed CC BY-NC 4.0** (Attribution-NonCommercial 4.0 International).
  This derived dataset is therefore released under **CC BY-NC 4.0** as well.
  Non-commercial use only. You must credit LoCoMo and this dataset.
  Licence decision: CC BY-NC 4.0, chosen by the user. The upstream `data/locomo/LICENSE.txt` says the same. (The arXiv abstract page lists CC BY-NC-SA 4.0; that difference is not used here.)
- Original dataset: https://github.com/snap-research/locomo (paper: https://arxiv.org/abs/2402.17753).
- The code in `scripts/` is under the repository's MIT licence.

Cite LoCoMo as: Maharana, A., Lee, D.-H., Tulyakov, S., Bansal, M., Barbieri, F., Fang, Y. (2024).
*Evaluating Very Long-Term Conversational Memory of LLM Agents.* ACL 2024.

## Contents

| file | what it is |
|---|---|
| `messages.csv` | one row per message, 5,882 rows, chronological inside each conversation |
| `probes.csv` | one row per question, 1,986 rows, with evidence ids and evidence ages |
| `split.csv` | conversation → train / dev / test (status: APPROVED by the user) |
| `labels/<sample_id>.csv` | source label files, one per conversation (`messages.csv` is generated from these) |
| `process/` | scoring worksheets, batch notes, the completion report, and calibration items |
| `CHANGELOG.md` | every version and every correction |

Round 8 cleanup: the v2 folder and the v1 labels were removed from the repo (git history keeps them). This folder keeps only the index files `messages.csv`, `split.csv`, `probes.csv`.

## Schema: `messages.csv`

| column | meaning |
|---|---|
| `sample_id` | LoCoMo conversation id (e.g. `conv-26`) |
| `msg_index` | 0-based position of the message in the conversation, chronological |
| `session` | session number of the message in LoCoMo |
| `dia_id` | LoCoMo message id (e.g. `D3:7`), used as evidence reference |
| `speaker` | speaker name, as in LoCoMo |
| `split` | train / dev / test (from `split.csv`) |
| `A_raw` | future usefulness, unnormalised: sum over questions that cite this message of `d = N-1-msg_index`, where `N` is the number of messages in the conversation. Each question counts a message once. |
| `A_norm` | `A_raw` divided by the largest `A_raw` in the same conversation, 4 decimals (range 0–1) |
| `B_level` | overview-ness, integer 1–5 (rubric R1, below) |
| `B_score` | `(B_level-1)/4` (0.00, 0.25, 0.50, 0.75, 1.00) |
| `B_reason` | short free-text reason written by the labeller |
| `notes` | `UNSURE` or `image-only`; empty in v1.0 (no row was marked UNSURE) |
| `batch_id` | scoring batch, e.g. `conv-26_b01` (batches of 40, see Known limits) |
| `rubric_version` | `R1` |

## Schema: `probes.csv`

| column | meaning |
|---|---|
| `sample_id`, `question_index` | conversation id, and the 0-based index of the question in LoCoMo's `qa` list (the question text is not included) |
| `category` | LoCoMo category number, copied from the raw file. Mapping taken from `data/locomo/task_eval/evaluation.py`: 1 = multi-hop, 2 = temporal, 3 = open-domain, 4 = single-hop, 5 = adversarial. The LoCoMo paper names the five types but does not give the numbers. |
| `probe_type` | `answerable` (has resolvable evidence), `adversarial` (category 5; LoCoMo gives `adversarial_answer` instead of `answer`), or `no_evidence` (LoCoMo gives no evidence) |
| `n_evidence` | number of resolved evidence messages |
| `evidence_ids` | resolved evidence `dia_id`s, `;`-separated |
| `evidence_sessions` | session of each evidence message, same order |
| `evidence_ages` | `d` for each evidence message (messages between it and the end of the conversation). This is the "age" used for the forgetting curve. |
| `dropped_evidence_ids` | ids in the raw file that do not exist in the conversation and were dropped (see below) |

## Scoring

**Score A (future usefulness, evidence-based).** A message gets `d` each time a question cites it. Because LoCoMo asks all questions at the end of a conversation, `d` equals the message's age in messages. Score A therefore favours old messages that are cited often. This is intended for the forgetting test, but it is a known bias (see Known limits).

**Evidence rule R1-E** (applied to the raw evidence strings before counting):
1. Split on `;` and spaces (for example `"D8:6; D9:17"` → two ids).
2. Repair `D:11:26` → `D11:26` (one case, conv-43).
3. Repair `D30:05` → `D30:5` (one case, conv-50, question 70). `D30:5` exists in the conversation and matches the question. This is a decision; see the CHANGELOG.
4. Drop the bare token `D` (one case, conv-42).
5. Drop ids that do not exist in the conversation: `D10:19` (conv-42) and `D4:36` (conv-47).
6. Count each id once per question.

Result: **2,820 evidence references** in total.

**Score B (overview-ness, judged by hand).** Each message was judged alone with rubric R1, without looking at its questions or evidence:

| level | meaning |
|---|---|
| 5 | states a lasting goal, plan, decision, identity, or big life change that shapes the whole conversation |
| 4 | states a general fact or pattern about a person or their life that still matters later |
| 3 | a specific fact or event with some general meaning |
| 2 | a specific detail that matters only locally in the conversation |
| 1 | greeting, sign-off, thanks, reaction, filler, a question with no content, or a one-off remark |

Full rubric: `process/` and the repository research notes. Distribution in v1.0: level 1 = 3,943 (67.0%), level 2 = 937, level 3 = 673, level 4 = 301, level 5 = 28.

## Rebuild and check

```bash
bash scripts/fetch_datasets.sh locomo                # fetches LoCoMo into data/ (git-ignored)
python scripts/build_locomo_r_dataset.py --check      # recomputes A, checks B and all totals; writes nothing
python scripts/build_locomo_r_dataset.py              # the same checks, then writes messages.csv and probes.csv
```

The build fails if any `A_raw` or `A_norm` differs from the recomputation, if any B field is inconsistent,
or if the totals differ from the expected values: 5,882 messages, 1,986 questions, 2,820 references, 4 without evidence, 446 adversarial.

## Known limits

1. **Hand-labelled score B.** The scores come from one labelling agent following the written rubric. A second-pass check on 30 train messages agreed on 24/30 (80%); see `process/second_labeller/README.md`. It was a same-agent run, not an independent labeller. Calibration gate R2 (30 blind items) scored **21/30** against the auditor's key; the limit was 4 misses. The gate was waived by the user for this release (decision D9 in `research/DECISIONS.md`). Treat score B as a noisy, rubric-bound label. The earlier R1 calibration run is void: the answer key was read before scoring (`process/calibration/CALIBRATION_R1_RESULTS_agent.csv`).
2. **Batch-size deviations (resolved by re-score).** conv-41 batch 16 (63 messages), conv-47 batch 17 (49 messages) and conv-48 batch 18 (1 message) were re-scored under the normal procedure. The 113 replaced rows are in `process/rescore/`, and `messages.csv` reflects the re-scored values.
3. **Age bias of score A.** All questions are asked at the end of a conversation, so `d` is the message's age. Score A rewards old, often-cited messages by design. Any result about "importance" must control for age.
4. **Thin near-distance buckets.** Only 207 citations fall in ages 0–49, against 920 at 400 and above (see `probes.csv`). Results for the youngest ages will be noisy.
5. **Split approved.** `split.csv` marks test = conv-41, conv-47; dev = conv-30, conv-44; train = the other six. Approved by the user (6/2/2). conv-41 and conv-47 must not be used for tuning.
6. **Four probes have no evidence** (`probe_type = no_evidence`). They are kept, flagged, and excluded from evidence-based analyses.
7. **Adversarial probes** (category 5, 446) are not answerable from evidence in the usual way. They should be scored separately (abstention), not in the forgetting curve.
8. **Simulated conversations.** LoCoMo conversations are generated by LLM agents, not recorded from real users.
