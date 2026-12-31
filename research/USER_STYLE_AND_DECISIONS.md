# How the user works: style, rules, and decisions (living ledger)

Read this before every task. Add to it whenever the user states a rule, a decision, or a preference. Keep the user's own words where possible.

## 1. Communication style
- Use simple, plain language. Explain technical terms in one line the first time (for example "R² = how much of the label the length explains").
- Lead with the answer, then the numbers, then the reasoning.
- No jargon without explanation. If a number needs context, say what it means for the decision.
- Say clearly whether a test PASSES or FAILS, and say it before any architecture change.
- Final reports only, unless the user asks for an update. Take the time needed, do the work, then report.
- When asked "is it good or not", give a direct verdict first.

## 2. Working rules
- **Save everything.** Every result, number, decision, and source goes to a file in the workspace (`results/ALL_NUMBERS.md` and the research notes). The user said: "always save results, all of them, document every number we will need."
- **Document as you go.** Anything from search, from the user's messages, or from results that will be needed later goes into a file.
- **Decide technical choices yourself** after searching for best practice. Ask the user only about project-wide choices (labels, targets, scope, architecture direction that changes the project).
- **Measure all metrics.** Accuracy alone is not enough. Report AUC, average precision, correlations, overfit gap, per-fold and per-seed results, and the length control.
- **Check for overfitting every time.** Train versus test gap is always shown.
- **Length is never hidden.** Show the length-only control and the partial correlation given length in every result.
- **Test one thing at a time.** Scorer first (r score). Retrieval is a separate test with its own metrics. Do not mix them.
- **Keep the sandbox honest.** If a number came from a proxy (for example TF-IDF instead of MiniLM), say so in the file and in the report.

## 3. Kaggle rules (from the user)
- One cell per experiment. Imports the package and the tests; the package is not re-implemented in the cell.
- Config (parameters) at the top of the cell. Only the parameters are edited.
- Per-job cache and resume. Budget stop between jobs.
- Print all results. Do not write result files unless asked (the saved model is an exception, because the user asked for it).
- SMOKE mode first. Check the SMOKE output before any full run.
- Seeds: 5 for neural models, one run for deterministic ones, paired comparison across 5 grouped folds.
- GPU only if it is faster and closer to the real environment. The frozen-MiniLM work runs on CPU.
- Kaggle output comes back to the repo through the GitHub Actions workflow.

## 4. Model and saving decisions
- Start from a pretrained model that already understands talk: `all-MiniLM-L6-v2`. The dataset is too small to train a language model from scratch.
- Do not generate embeddings and store them as the product. Load the model, remove its output layer, freeze the rest, add our layers.
- Trained heads (small) are saved to `models/` in the repo, so later tasks load them instead of retraining. The MiniLM weights are not committed (they are about 90 MB; fetch them on Kaggle).
- Length (log of word count) is an input to the head.
- Imbalance: keep all data, use class-weighted loss, computed on the training pool only. Judge on AUC and average precision, not accuracy.
- Per-conversation adaptation: causal percentile among earlier messages of the same conversation. Old scores may change as the conversation grows, because the window grows.

## 5. Label decisions
- Main target: A2 continuous = cited_by_questions / conversation maximum. (Decided 2026-12-23 by the user.)
- Binary cited ≥ 1: sensitivity check only.
- Circle: keep grouped folds (training never sees test conversations). Report A2 as "same-source" and B2 as "independent".
- B2 (human rubric, single labeller) is the only label not built from questions. It is the independent check.

## 6. Evaluation decisions
- Grouped cross-validation over the 10 LoCoMo conversations, in five fixed pairs (see CONTRACT_V3 §13.2).
- Nested selection: hyperparameters are chosen only inside each outer training pool.
- Pass marks (contract v3.2 §13.4): margin of at least 0.05 over the best control for correlation; at least 3 points for recall; CI above 0; holds in at least 3 of 5 folds.
- Reporting: each test states the question, the result, the claim, the answer, the test size, and whether the size is legitimate.

## 7. Known conflicts to flag in reports
- "3+ seeds" rule (master rules) versus the removal of the seed-stability test T4 (D35). The user said to remove T4 if not relevant. Flag this in every report.
- The transformer bake-off size was chosen after one look at held-out F1 (ρ 0.05 → 0.25). Disclose in every report that cites it.

## 8. Vision (from the user, in their words)
- "We create something that can sort messages depending on a future prediction of the need for the messages. That makes getting the messages that are needed easier."
- "We can predict the kind of talk that will be needed in the future more than others."
- "Give big r to things that are most likely to be needed. This is the scorer. We must measure its accuracy and make sure it is not overfitted."
- "Retrieval is another thing. It depends on the retrieval algorithm. Many messages have big r. Which get retrieved is another question, with its own metrics."
- "The scorer must take all the current messages until now and produce new r scores for each. The next message updates all r, and the new message gets an r."
- "Make the model adapt to each conversation, not give global scores."

## 9. Open items (not yet decided)
- Whether old scores should be re-ranked as the conversation grows (the "update all r" rule). Current working answer: yes, through the causal percentile over the growing window.
- Whether to test an unfrozen top MiniLM layer (ablation only if the frozen head shows signal).

## 10. Added 2026-12-23 (round 3, from the user's latest messages)
- "Write and save each decision, vision, or style you can get from my writing, every message, so you are ready and always understand my way of doing things." -> this file is updated every round. Keep it current.
- "Remove the MiniLM output layer entirely before adding our layers." -> the encoder is loaded as the bare encoder (AutoModel, no MLM or classifier head), frozen, mean-pooled to 384 numbers. Our layers are added on top.
- "Now the architecture: what are our layers?" -> answered in research/LABEL_DECISIONS.md section E and in the scorer code. Layers are listed explicitly in each arm.
- "Retest on Kaggle multiple archs to know the best. Make sure to have all metrics: accuracy and so on." -> arms compared on Kaggle with 5 seeds, all metrics printed (correlations, AUC, AP, accuracy at the prevalence cut, balanced accuracy, precision, recall, overfit gap, partial correlation given length, length control).
- "Now we only test the scorer." -> retrieval is NOT tested in this round. Retrieval gets its own metrics later.
- "Overfitting: fix this, and check whether imbalance still has an effect. Give me the best options." -> options are given in research/LABEL_DECISIONS.md section I (added this round), with measured effects in the results.
- "Length: I am afraid of not taking length as input." -> length is an input to every head. Each result also shows the length-only control and the partial correlation given length.
- "Scorer must take all current messages until now and produce new r for each; the next message updates all r." -> scoring is causal: each r uses only messages up to its time. The causal percentile is recomputed as the conversation grows (old values can change only through the window, never through the future).
- "Save the model from Kaggle to the repo so later tasks load it." -> the heads are saved to models/scorer/ through the workflow. The MiniLM weights are not saved.
- Process rule the user confirmed: SMOKE first, check the SMOKE output, then the full run. The SMOKE run for this round passed on Kaggle (commit af321ae, run 52852878405, RESULT: RUN_OK).
- The user prefers explanation in plain words: avoid unexplained terms like "frozen", "partial", "PR-AUC" without a one-line meaning.

## 11. Added 2026-12-30 (round 4, latest user messages). NEWER DECISIONS OVERWRITE OLDER ONES.
- "I have changed my mind: each message updates all rs." -> the scorer updates every earlier message's r each time a new message arrives (per-message shift). Supersedes the session-end refresh (D44, D45) for the NEW model. The session-end rule stays as a comparison arm only.
- Training label (user's own words, kept): give the agent one message at the beginning; it gives an r by the content of that message (a hi message gets a low r, even as the first message; important information gets a bigger r). Then it takes the next message and now has two: it updates the first r depending on the second message, and gives the second message its own r. The idea: a user may talk about a topic, close it, then reopen it in a later message. The old messages on that topic then go up in that update, because the user is likely to open that topic again. These rs are the targets. They accumulate: each message has several rs over time, organised and ordered.
- The user then asked whether the targets can train and test the model (yes, that is the plan), and whether this fits retrieval (answered in D55).
- "Which layer is removed: I don't know, do the best." -> the agent chooses. Decision in D56.
- "Are we ready to make him make the dataset, or what? Take your time, think step by step, reread everything, document what I say."
- Correction by the assistant: the full per-step table is 1.8 million values (sum over conversations of n(n+1)/2), not 1.6 million. Still not possible to write by hand, so the agent writes only the new values and the table is built from them (D55).

## 12. Added 2026-12-30 (latest user messages). Newer decisions overwrite older ones.
- The labeller's r must be intelligent and dynamic, not a hardcoded rule ("not systematic"). The agent decides, from its own point of view, how likely a message is to be reused in the future, and how each old message's r should change as the chat goes on.
- Old messages can go up or down. Not only up. A topic that fades lowers the earlier messages on it.
- Each message keeps all the r values it takes, over time, in the dataset.
- The user asked why 1.8 million values. Recorded answer: storage is small (about 18 MB); the issue is only writing them by hand. The fix: agent writes arrival values and changes, the full history is rebuilt by code (D58).
- r is not global. It is relative inside each conversation. Conversations do not affect each other.
- User asked: "are we ready or not? any other misunderstanding?" Answer recorded in the audit (D58 choices awaiting user).
- The addendum "one r per message, no per-step values" and the +1 rule are both withdrawn.

## 13. Added 2026-12-30 (latest user messages; NEWER decisions overwrite older ones)
- r means: how much this message is likely to be reused later, depending on the current context.
- Everything is relative to the current context. r is relative to the conversation. The current context is NOT the whole conversation.
- The model gives a score from 0 to 10.
- No reproducibility requirement. The labelling is dynamic, done by the agent (not a fixed rule).
- Training and testing: one message, then two, then three, and so on, one conversation at a time. The model predicts the current r for every message seen so far. The test compares with the current r.
- Avoid imbalance and bias by techniques. Use a small model to avoid overfitting.
- No ground truth from outside, and no citation count. Our dataset, with our ground truth, is what the model is tested against.
- The repo must hold every version and type of dataset we create, so users can use them.
- The user stopped the labelling agent mid-work to change the design. The agent must be told what changed (see the prompt, section 0).
- User asked for: decisions updated to the vision; the full new prompt for the agent; a statement of what changed and an apology for the interruption.

## 14. Added round 7 (user statements; these override earlier ones where they conflict)
- Remove the GRU. Test one model. Design it properly.
- Margin: 0.10 is good (the assistant chose the value).
- The context rule is NOT wanted. The user asked who proposed it: the assistant did, in round 6. Remove it.
- When a new message arrives, ALL old messages get new r values. Retrieval has all messages with all their r values to choose from.
- Labeller: sees one message ahead or more, then gives each old message a score for the usefulness of these messages for the future message(s). Labels then have ground truth. Each message has many r values over time (accumulative). This is for the labeller only; training and inference never see the future.
- Model: the output is not fixed. Step t produces t numbers. The input grows as well. Embeddings and scores are produced again at each step. Needs a new architecture. Search, cut the unsuitable options, come back with a discussion (done: research/ARCH_OPTIONS_V5.md).
- Two things are open and must not be merged: (1) the dataset labelling (new prompt for the labelling agent, a new dataset version), (2) the model architecture trained on those labels.
- Do not decide these alone. The assistant may decide only small technical details (buckets, sizes, names).
