# Scorer v2 design (round 4): one merged model, time-aware, shifting scores

Status: DESIGN ONLY. Nothing here is built or measured yet. Decisions are recorded so the next build follows them.
Written 2026-12-23. Plain-language summary first, then details and sources.

## 0. Plain summary
- We keep MiniLM, but drop its top transformer layer (layer 6 of 6). The top layer is replaced by our new time-aware block.
- One model: MiniLM layers 1–5 → mean pooling per message → time-aware block → one score r per message.
- The block reads messages in order. At each time T it gives every message so far a score. Old scores can change as the chat grows (you chose this).
- Two versions to try: (a) layers 1–5 frozen, (b) layers 1–5 fine-tuned with a small learning rate. Both train the new block.
- Accuracy: the 0.43 is a correlation, not accuracy. Accuracy as "share of right answers" was measured only as "accuracy at cut" and was 0.770 against 0.757 for always-"not cited". That is almost no gain. Section 2 explains and lists the metrics to use.

## 1. Mechanism in detail
Input: a conversation of n messages in time order, each with words and a label A2 (same-source) and B2 (independent rubric).

Step A, per message (inside the merged model):
1. Tokens go through MiniLM layers 1–5 (layer 6 removed). The model's own layer-5 output is a set of token vectors.
2. Mean pooling over real tokens gives one vector e_t (384 numbers) per message.
3. e_t and log(1+words)/5 (length, as an input) form the input x_t (385 numbers).

Step B, time-aware block (replaces layer 6):
- Candidates: GRU (old, baseline), Mamba-style selective state-space block (new), causal attention (small, windowed). All are causal: state at time t uses only messages 1..t.
- Output at each time is a raw score s_t (one number per message).

Step C, shifting score (your rule "old r values shift as the chat grows"):
- At time T (messages 1..T are known), normalise each message's raw score with the running mean and standard deviation of the scores so far:
  z_{t|T} = (s_t − μ_T) / σ_T, using only messages 1..T.
- r_{t|T} = sigmoid(a · z_{t|T} + b), with a and b learned. Values are in (0, 1), which fits the A2 target.
- When message T+1 arrives, μ and σ change, so r of every earlier message changes. That is the shift you asked for.
- Why not a rank percentile: a rank cannot be trained by gradient descent. The z-score is differentiable and causal. A soft-rank is an alternative; test it only if the z-score fails.

Step D, training ("trained that way"):
- For every conversation, compute r_{t|T} for all pairs t ≤ T in one vectorised pass (a triangular matrix of size n×n, n about 600–700). This is the same as training prefix by prefix, but faster.
- Loss: binary cross-entropy with soft targets A2 (values between 0 and 1), averaged over all valid pairs (t ≤ T). Optional positive weight for imbalance (tested as a separate arm).
- Evaluation: the score used for the correlation test is r at T = end of conversation (all messages known). The retrieval test (later) uses r at the query time T.

## 2. Accuracy and metrics (what "how accurate is the system" means)
Accuracy as a single share is misleading here: 75.7% of messages are never cited, so "always no" already scores 75.7%.

Measured so far (round 3, full run, pooled over 5 folds, ridge with length input):
- Correlation with A2 (rank agreement, 0 = none, 1 = perfect): 0.426. Length alone: 0.348.
- AUC for "cited at least once" (chance = 0.5): 0.781.
- Average precision for "cited at least once" (chance = 0.243): 0.518.
- Accuracy at the cut (predict top 24.3% as cited): 0.770 vs 0.757 for always-"no". Balanced accuracy: 0.687 (chance = 0.5).

Metrics to report from now on (all, for every arm):
- Ranking: Spearman with A2 (same-source) and with B2 (independent), with 95% CI from a bootstrap over conversations.
- Partial correlation given length (must be above 0 with CI excluding 0).
- Classification: AUC, average precision (report the chance level next to it), balanced accuracy at the cut, precision and recall at the cut, plain accuracy only with the majority baseline beside it.
- Retrieval (separate round, but planned now): Recall@budget (share of needed messages inside a word budget), nDCG@k, MRR, precision of the retrieved set, evidence yield per budget word, redundancy, old-evidence recall by age. Literature uses Recall@k, MRR, nDCG@k (AgentMemBench, arXiv 2608.00009) and Recall@3 (IMPRINT, arXiv 2612.30095).
- Overfitting: train versus held-out gap for every metric above.
- Stability: standard deviation over 5 seeds (neural arms), one run for deterministic arms.

## 3. Choices and why (with sources)
### 3.1 Sequence block: Mamba-style selective SSM, GRU as baseline
- Mamba (Gu and Dao, arXiv 2312.00752): input-dependent state update, linear time in sequence length. The paper shows selective layers beat non-selective ones in a controlled comparison. Mamba-2 (2024) gives a simpler, faster form (about 25 lines of minimal code). https://arxiv.org/abs/2312.00752
- Decision: implement a small selective block in pure PyTorch (no custom CUDA), state size 16, width 64. Keep GRU as the baseline arm so the gain is measured, not assumed.
- Risk: with about 10 conversations, a bigger sequence model overfits more. The frozen-embedding GRU from round 3 scored 0.07 and was unstable (sd 0.12). The new arms must beat ridge, not just GRU.

### 3.2 Which MiniLM layers
- Remove the top layer (layer 6). Keep layers 1–5.
- Literature (freezing lower layers): freezing the bottom 25–50% of layers helped in few-shot text classification, with gains up to about 8% macro F1 over full fine-tuning (BlackboxNLP 2022, aclanthology.org/2022.blackboxnlp-1.19). Freezing more than 50% started to hurt. Our two arms are: layers 1–5 frozen (all frozen) and layers 1–5 fine-tuned with a small learning rate. A middle option (freeze bottom 3) is a third arm if the first two disagree.
- Top-down thinking: later layers carry task-specific features and are the ones to adapt (fermi.ai, 2026, summary of the standard practice).

### 3.3 Overfitting controls
- Early stopping on an inner split of conversations (kept).
- Learning rate for the MiniLM layers: 10 times smaller than for the new block (layer-wise rates, standard practice).
- Dropout 0.1–0.2 in the new block; weight decay chosen by inner folds.
- Keep the block small (about 50k parameters). The MLP head of round 3 had 25k parameters and overfit (gap 0.14).

### 3.4 Imbalance
- Keep all messages. Test weighted and unweighted loss as arms. Round 3 showed weighting hurt on the A2 target (−0.013 correlation), so the default is unweighted.

### 3.5 Evaluation design (unchanged where possible)
- Five grouped folds (contract v3.2 §13.2), nested inner selection, 5 seeds for learned arms, one run for ridge and length.
- Paired cluster bootstrap over conversations (1000 resamples). With only 10 conversations the CIs are rough, and this is stated in every report.
- Pass rule: the contract T2 rule (margin ≥ 0.05 over the best control, CI above 0, at least 3 of 5 folds, partial correlation given length above 0). Flag: 0.05 may be above the label's ceiling, because the independent B2 label only reaches about 0.55 with ridge. Decide the margin before the run, not after.

## 4. Arms for the next run (planned, not built)
| Arm | Layers 1–5 | Time block | Shift rule | Purpose |
|---|---|---|---|---|
| ridge_A2 (control) | frozen (no training) | none | none | best control |
| shift_gru_frozen | frozen | GRU | z-score shift | does shifting help a GRU |
| shift_mamba_frozen | frozen | selective SSM | z-score shift | new block, frozen encoder |
| shift_mamba_ft | fine-tuned (small LR) | selective SSM | z-score shift | your option 2b |
| noshift_mamba_frozen | frozen | selective SSM | none (raw score) | isolates the shift rule |
| shift_mamba_frozen_wtd | frozen | selective SSM | z-score shift | imbalance test |
Compute: fine-tuning needs the GPU (Kaggle T4, allowed by you). Frozen arms run on CPU or GPU.

## 5. Sources (checked 2026-12-23)
- Mamba: Gu and Dao, "Mamba: Linear-Time Sequence Modeling with Selective State Spaces", arXiv 2312.00752 (2023, v2 May 2024). https://arxiv.org/abs/2312.00752
- LoCoMo full benchmark, 10 conversations, 1,986 questions, 1,536 with evidence labels (our dataset matches): Maharana et al., ACL 2024; https://snap-research.github.io/locomo/ ; description of the full release: https://mnemoverse.com/docs/technology/benchmarks/locomo
- IMPRINT (ICLR 2027 submission), sparse rare-token retrieval beats dense retrieval on LoCoMo (+15.8 Recall@3 at most); arXiv 2612.30095. Use as a strong baseline for the retrieval round. https://arxiv.org/pdf/2612.30095
- AgentMemBench, arXiv 2608.00009 (June 2026): metrics Recall@k, MRR, nDCG@k, answer F1, faithfulness, footprint. Use the same metric names. https://arxiv.org/abs/2608.00009
- Microsoft hybrid memory paper (Oct 2026, reported by MemU blog): episodes plus relation tuples; reports LoCoMo LLM-judge scores; author-reported only. https://memu.pro/blog/long-term-agent-memory
- Layer freezing for few-shot text classification: BlackboxNLP 2022 workshop paper, https://aclanthology.org/2022.blackboxnlp-1.19.pdf
- Selective layer freezing for sub-3B LLMs (MDPI Applied Sciences, Sept 2025): freezing bottom 25–50% kept or improved full fine-tuning and cut memory; https://www.mdpi.com/2076-3417/15/19/10434
- Training-free layer selection for partial fine-tuning (Information Sciences, 2026): up to 75% fewer trainable parameters, competitive results; https://www.sciencedirect.com/science/article/pii/S0020025526001350
- Sentence-transformer practice on small data (community guide, Jan 2025, not peer-reviewed): freeze lower layers, train top 2–4, dropout and weight decay, early stopping. https://zilliz.com/ai-faq/what-should-i-do-if-the-finetuning-process-for-a-sentence-transformer-model-overfits-quickly-for-example-training-loss-gets-much-lower-than-validation-loss-early-on
- Earlier sources (round 2): SetFit (arXiv 2209.11755), "Remembering the Flow" (accumulated history helps only in a conversation-aware space), Buda et al. (arXiv 1710.05381).

## 6. Decisions recorded from the user (round 4)
- Old r values shift as the chat grows: YES.
- Remove the top MiniLM layer and replace it with the new layer: YES. Try (a) rest frozen and (b) fine-tune all.
- Kaggle GPU: allowed any time; document each run and its cost.
- Keep the model small; avoid overfitting; compute all metrics; record all searches in the repo.
- Keep GRU as baseline; add a newer block (Mamba-style).

## 7. Open questions (for the user)
- Margin for the pass rule: keep 0.05, or set a lower margin because the label ceiling is about 0.55 on the independent label?
- Should retrieval (IMPRINT and BM25 baselines) be the next round, once one scorer arm beats ridge?
