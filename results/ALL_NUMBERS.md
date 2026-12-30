# ThetaTree: every number so far

Purpose: one place for all numbers we will need in the report. Each block says where the number came from. Where a raw file exists, it is listed. Plain-language meaning is given in `research/LABEL_DECISIONS.md`.

Terms:
- **Recall@B** (also "Recall any at B"): share of test questions whose evidence message is in the memory returned within a word budget B.
- **ρ (rho), Spearman**: rank correlation, from -1 to 1. Higher means the score orders messages more like the label.
- **CI**: 95% confidence interval.
- **Margin over length**: the scorer's ρ minus the best length-only ρ.

---

## 1. Dataset and labels

Source: `datasets/thetatree-locomo-r-v2/` (origin commit `800c759`), LoCoMo `locomo10.json`.

| Item | Value | Source |
|---|---|---|
| Conversations | 10 (conv-26, 30, 41, 42, 43, 44, 47, 48, 49, 50) | label-check run |
| Messages | 5,882 | label-check run |
| Questions per conversation | 105 (conv-30) to 260 (conv-42); total 1,986 across all 10 | `norm_check_output.txt` |
| Max citations per conversation | 5 to 9 (conv-26: 8, conv-30: 5, conv-41: 6, conv-42: 8, conv-43: 5, conv-44: 8, conv-47: 9, conv-48: 8, conv-49: 8, conv-50: 7) | `norm_check_output.txt` |
| Messages with cited ≥ 1 | 24.3% (1,430 of 5,882, computed from the 0.243 share) | label check |
| Messages with cited = 0 | 75.7% | label check |
| Messages with cited ≥ 2 | 12.8% of all messages | label check |
| B2_pct at its lowest value | 66.9% | label check |
| Per-conversation positives (cited ≥ 1) | conv-26: 134, conv-30: 75, conv-41: 128, conv-42: 180, conv-43: 168, conv-44: 126, conv-47: 132, conv-48: 168, conv-49: 186, conv-50: 133 | `norm_check_output.txt` |

## 2. Label vs length (label check)

Source: `results/label-check/RESULTS.md`, script `results/label-check/label_check.py`.

| Measure | Value |
|---|---|
| Spearman(A2, log words) | 0.348 |
| Spearman(B2, log words) | 0.521 |
| Spearman(cited, log words) | 0.346 |
| R² of A2 on log words | 0.096 |
| R² of B2 on log words | 0.257 |
| Spearman(A2, B2) | 0.569 |
| Spearman(A2 residual, B2 residual), after removing log words | 0.486 |
| AUC of log words for cited ≥ 1 | 0.728 |
| AUC of B2 for cited ≥ 1 | 0.809 |
| AUC of A2 for cited ≥ 1 | 1.000 (identical by construction) |
| Within-length-quintile AUC, A2 | 1.000 in all five bins |
| Within-length-quintile AUC, B2 | 0.661, 0.783, 0.766, 0.764, 0.739 (bins by words: 1–12, 12–17, 17–23, 23–32, 32–87) |
| Quintile counts (n / cited) | 1,220/93, 1,426/187, 1,398/281, 1,323/404, 1,258/606 |
| Logistic log-loss, length only | 0.4932 |
| Logistic log-loss, length + B2 | 0.4063 |
| Logistic log-loss, length + A2 | 0.0803 (A2 contains the answer; not a fair test) |

Verdicts from this block:
- Length check: PASS (label is not mainly length).
- Label as an independent test: FAIL (A2 is the citation indicator itself).
- Class balance: FAIL (24.3% positive).

## 3. Normalization check (A2 vs alternatives)

Source: `results/label-check/norm_check.py`, output `results/label-check/norm_check_output.txt`.

| Candidate label | Share > 0 | Spearman with log words | R² on log words | AUC for cited ≥ 1 |
|---|---|---|---|---|
| A2 = cited / conversation max (current) | 0.243 | 0.348 | 0.096 | 1.000 |
| Raw cited count | 0.243 | 0.346 | 0.096 | 1.000 |
| cited / number of questions in conversation | 0.243 | 0.347 | 0.096 | 1.000 |
| Binary cited > 0 | 0.243 | 0.339 | 0.110 | 1.000 |
| Rank percentile of cited within conversation | 1.000 (every message gets a value; the 'share > 0' is not meaningful here) | 0.288 | 0.117 | 1.000 |

What this shows:
- Dividing by the conversation maximum keeps the order inside each conversation. It only changes the scale, so it does not change which messages rank above which in that conversation.
- Across conversations, the scale changes by about 1.8× (max 5 to 9). This could affect pooled ranking slightly. The effect is small: pooled ρ is 0.348 with A2 and 0.346 with raw counts.
- The label is effectively binary: cited or not. Counts add little beyond that.
- Normalization is not the main reason for poor results. It is still worth a sensitivity run (see decisions file).

## 4. Main run, MiniLM frozen embeddings, 5-fold grouped CV

Source: run `52779177336`, commit `0f8c4b6`, `results/kaggle-main/latest.md`. Embedder `sentence-transformers/all-MiniLM-L6-v2`. 5,882 held-out messages, 10 conversations, 1,535 answerable probes (231 to 351 per fold). Budgets [50, 100, 200, 400] words.

### Test 1 and 3 (recall, rival comparison)
| Item | Value |
|---|---|
| M3 (ours) Recall any @ B=100, pooled | 24.56% (CI 22.28–26.78) |
| Best rival M1 (flat similarity) @ B=100 | 21.89% |
| Difference M3 - M1 @ B=100 | +2.67 points (CI 1.04–4.23) |
| Folds meeting +3 points | 0 of 5 |
| Verdict | FAIL (needs ≥ 3 points, CI above 0, ≥ 3 of 5 folds) |
| M3 @ B=50 / 100 / 200 / 400 | 14.14% / 24.56% / 35.57% / 48.86% |
| M2 NavTree vs M3 @ B=200 | M2 ahead by 3.52 points |
| M2 NavTree vs M3 @ B=400 | M2 ahead by 5.28 points |
| M0 recency @ B=100 | 0.20% |
| M1 flat @ B=400 | 43.65% |
| Length control vs M3 @ B=100 | M3 minus length +0.59 (CI −0.91 to 2.21). Weak claim. |

### Test 2 (correlation with label A2)
| Item | Value |
|---|---|
| ρ(r, A2_norm) | 0.358 (CI 0.336–0.379) |
| Best length control ρ | 0.348 |
| Margin over length | 0.010 (CI −0.016 to 0.033). FAIL (needs ≥ 0.05) |
| Partial ρ given log(words) | 0.239 (CI 0.215–0.261). CI excludes 0. |

### Test 2b (per conversation)
| Item | Value |
|---|---|
| Median per-conversation ρ | 0.350 |
| Min | 0.261 |
| Max | 0.446 |
| All positive? | Yes. PASS. |

### G1 (dev check at B=100, M3 vs M1)
| Item | Value |
|---|---|
| Mean difference | +3.11 points |
| Per fold | 2.37 to 3.79 |
| Verdict | PASS (margin 1.0 point) |

### Evidence radius by percentile (pooled, n = 309 in folds)
| Item | Value |
|---|---|
| Mean radius of evidence messages | 0.703 |
| Share of evidence messages in top quartile of radius | 51.3% |
| Mean A2 of evidence messages | 0.937 |
| Share of evidence messages in top quartile of A2 | 100% |

### Pooled "why" numbers (1,535 probes)
| Budget | M3 | M1 | M2 |
|---|---|---|---|
| B=100 Recall | 0.2456 | 0.2189 | 0.2039 |
| B=200 Recall | 0.3557 | — | 0.3909 |
| B=400 Recall | 0.4886 | 0.4365 | 0.5414 |

Evidence-session coverage at B=400: M2 0.927, M3 0.879, M1 0.891.

## 5. Bake-off, five scorers on frozen MiniLM features

Source: run `52797413711`, contract `research/ARCH_BAKEOFF_CONTRACT.md` (v1), results `research/ARCH_BAKEOFF_RESULTS.md`. Verdict rule: BEATS_RIDGE if seed-mean ρ ≥ ridge + 0.02, seed-mean ≥ ridge in ≥ 3 of 5 folds, and gap ≤ 0.10. `age` is not an input.

| Scorer | Seed-mean ρ | Seed sd | Diff vs ridge | Folds ≥ ridge | Gap | Recall@100 | Verdict |
|---|---|---|---|---|---|---|---|
| Ridge (control) | 0.3603 | — | — | — | — | 0.2502 | — |
| MLP | 0.3990 | 0.0029 | +0.0387 | 5 of 5 | 0.028 | 0.2580 | BEATS_RIDGE |
| GBM | 0.3928 | — | — | — | 0.134 | — | NO |
| GNN | 0.3735 | — | +0.013 | — | 0.203 | — | NO |
| Transformer (small) | 0.2755 | — | −0.085 | — | 0.417 | — | NO |
| Length control | 0.3527 | — | — | — | — | — | — |

Notes:
- The MLP and the other neural scorers take `log1p(words)/5` as an input. Ridge does not. Part of the MLP's gain may come from length. MLP ρ with length (pooled) is 0.759.
- Held-out partial ρ given length is still positive, so the signal is not only length.
- Disclosure: the transformer's size was chosen after one look at held-out F1 (ρ 0.05 to 0.25). Kaggle nested selection is unaffected, but this must be stated in the report.
- Seed rule (decided from search): 5 seeds for neural scorers, one run for deterministic scorers, paired decision across 5 grouped folds.

## 6. Test suite

| Item | Value |
|---|---|
| Earlier run | 69 tests passed (`/tmp/pyenv`) |
| After `ef28be4` | 78 passed, including 9 diagnose tests |
| Current sandbox | `/tmp/pyenv` is gone; not rerun yet |

## 7. Kaggle runs (IDs)

| Run | Purpose | Commit / status |
|---|---|---|
| `52779177336` | Main MiniLM run | `0f8c4b6` |
| `52797413711` | Bake-off | `35678c6` cell |
| Why follow-up (`kaggle-why`) | Residual head on MiniLM | Not yet run |

## 8. Pass marks (contract v3.2 §13.4)

| Test | Pass mark | Result |
|---|---|---|
| T1/T3 rival | M3 beats best rival by ≥ 3 points Recall@100, pooled, CI above 0, in ≥ 3 of 5 folds | FAIL |
| T2 correlation | ρ(r, A2) beats best control by ≥ 0.05; partial ρ given log(words) > 0, CI excludes 0 | FAIL (margin 0.010) |
| T2b per-conversation | Per-conversation ρ positive | PASS |
| G1 dev check | M3 vs M1 at B=100 beats margin 1.0 point | PASS |
| T4 seed stability | Removed (D35) | — |

## 9. Open numbers to produce

- Label check with balanced weighting (not yet run).
- Normalization sensitivity: scorer trained on each label candidate, on Kaggle (not yet run).
- Residual head on MiniLM vs length (not yet run).
- Trainable MiniLM head with causal per-conversation normalization (not yet run).
- Re-run of the test suite in the current sandbox (not yet run).

---

## 10. Round 2 local proxy tests (2026-12-23)

Script: `results/label-check/fix_tests.py` (args: repo root, locomo json, logistic C). Output: `results/label-check/fix_tests_output.txt` (C = 1.0, 0.1, 0.01).

IMPORTANT: this uses a TF-IDF text encoder (1–2 word n-grams, min_df 2, fit on training pool) plus log(words)/5, not MiniLM. MiniLM cannot be downloaded in this sandbox (HuggingFace host not allowed). Treat these as a proxy. The real check runs on Kaggle with MiniLM.
No tuning: C was fixed per run. The C sweep was looked at on the test pairs, so it is not a clean selection; nested selection is needed.
Grouped folds: sorted conversations paired (conv-26,30), (41,42), (43,44), (47,48), (49,50), as in CONTRACT_V3 §13.2.

### 10.1 Citation consistency
| Item | Value |
|---|---|
| Messages whose recounted citations differ from stored `cited_by_questions` | 0 of 5,882 |

### 10.2 Binary label (cited ≥ 1), class weighting (C = 1.0, pooled over 5 pairs)
| Variant | Test AUC | Fold AUC range | Train AUC | Test AP (random 0.243) | ρ with A2 | ρ with B2 | ρ with A2 given log words |
|---|---|---|---|---|---|---|---|
| Unweighted logistic | 0.830 | 0.819–0.843 | 0.946 | 0.576 | 0.499 | 0.672 | 0.341 |
| Class-weighted logistic | 0.832 | 0.821–0.844 | 0.955 | 0.578 | 0.503 | 0.670 | 0.341 |
| Length-only control | 0.726 | 0.706–0.749 | 0.728 | 0.453 | 0.345 | 0.523 | −0.065 |
| Ridge on A2 (continuous) | 0.812 | 0.793–0.840 | 0.973 | 0.568 | 0.473 | 0.606 | 0.347 |
| Ridge on B2 (continuous) | 0.819 | 0.811–0.823 | 0.846 | 0.567 | 0.484 | 0.659 | 0.350 |

### 10.3 Regularization sweep (overfitting check), binary label
| C | Unweighted test AUC | Unweighted train AUC | Weighted test AUC | Weighted train AUC | Unweighted AP | Weighted AP | Weighted ρ with A2 | Weighted partial ρ given length |
|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.830 | 0.946 | 0.832 | 0.955 | 0.576 | 0.578 | 0.503 | 0.341 |
| 0.1 | 0.802 | 0.848 | 0.809 | 0.857 | 0.547 | 0.558 | 0.469 | 0.332 |
| 0.01 | 0.754 | 0.813 | 0.790 | 0.814 | 0.482 | 0.538 | 0.441 | 0.320 |

Reading:
- Strong regularization (C = 0.01) shrinks the train/test gap, but lowers test scores.
- Class weighting helps only when regularization is strong (AUC +0.036, AP +0.056 at C = 0.01). At C = 1.0 it is neutral (+0.002 AUC).
- Length-only control's fold AUC does not change with C (it is a single feature, so shrinkage keeps ranking), but its pooled AUC does.

### 10.4 Causal per-conversation percentile vs global score (class-weighted)
| C | Global ρ with A2 | Percentile ρ with A2 | Global ρ with B2 | Percentile ρ with B2 | Global AUC | Percentile AUC | Per-conversation mean spread (sd) |
|---|---|---|---|---|---|---|---|
| 1.0 | 0.503 | 0.503 | 0.670 | 0.668 | 0.832 | 0.832 | 0.09 (min −0.77, max −0.45) |
| 0.1 | 0.469 | 0.474 | 0.664 | 0.658 | 0.809 | 0.813 | 0.07 (min −0.31, max −0.10) |
| 0.01 | 0.441 | 0.446 | 0.638 | 0.632 | 0.790 | 0.794 | 0.02 (min −0.06, max −0.01) |

Reading: the per-conversation scale issue is small for this proxy. Causal percentile changes ρ by at most 0.005. Check it again on MiniLM before deciding.

### 10.5 Length-only control (same pairs, C = 1.0)
| Item | Value |
|---|---|
| AUC | 0.726 |
| ρ with A2 | 0.345 |
| ρ with B2 | 0.523 |

## 11. Cross-check of label definitions (what each label means)
| Label | Source | Positive share | Used for |
|---|---|---|---|
| A2_norm | cited / conversation max | 24.3% > 0 | Sensitivity, continuity with earlier results |
| cited ≥ 1 (binary) | cited_by_questions > 0 | 24.3% | Main training target (proposed) |
| B2_pct | human rubric percentile (single labeller) | 66.9% at lowest value | Independent check (not citation-based) |

## 12. Sources used for the architecture decision (round 2)
- SetFit: contrastive fine-tuning of a sentence transformer on few labels, then a logistic head. Works when the classes are already separable in the encoder's space. https://huggingface.co/docs/setfit/en/conceptual_guides/setfit and https://neurips.cc/virtual/2022/59465 (arXiv 2209.11755).
- "Contrast Is All You Need" (LEDGAR, SetFit vs vanilla fine-tuning): SetFit used 400–1,600 samples and matched or beat vanilla fine-tuning on 9,756–18,734 samples on micro/macro F1. https://arxiv.org/html/2307.02882.pdf
- "Remembering the Flow" (accumulated history in turn representations): helps only in a conversation-aware space (Dialog2Flow). Over MiniLM and MPNet it is flat to slightly negative (win rate 41–48%, none significant). https://sedici.unlp.edu.ar/bitstream/handle/10915/201973/Documento_completo.pdf-PDFA.pdf?sequence=1&isAllowed=y
- MemRouter (frozen backbone, small trained heads, ~12M trainable parameters): https://arxiv.org/html/2605.00356
- Trained persistent memory for frozen decoder-only LLMs: https://arxiv.org/html/2603.22329v1
- Buda, Maki, Mazurowski (2018), class imbalance in CNNs (oversampling dominant; undersampling discards data): https://arxiv.org/abs/1710.05381
- Practice notes on weighting vs focal loss (informal sources; used only for "validate on natural distribution" and "do not stack weights with oversampling"): https://blog.vguerra.net/notes/class-imbalance/ and https://datarekha.com/interview/deep-learning/class-imbalance-in-deep-learning/

---

## 13. Scorer architecture run on Kaggle (round 3, full run)

Runs: SMOKE `52851896595` (commit `af321ae`, RESULT: RUN_OK, 3.5 min, 3 epochs, numbers not results). FULL `52853789511` (commit `e542852`, 26.6 min, ALL JOBS COMPLETE, RESULT: RUN_OK). Full log: `results/kaggle-scorer/latest.md`. Heads: `models/scorer/`.
Earlier cancelled run `52851728496` (SMOKE off, pushed by mistake before SMOKE was checked): cancelled in GitHub; the Kaggle kernel may have been pushed under the same name, but the later pushes replaced it. Its output is not used anywhere.

Setup: frozen all-MiniLM-L6-v2, output layer removed (bare encoder, mean pooling, 384 numbers) + log(1+words)/5 = 385 inputs. Five fixed fold pairs (contract §13.2). Test = every message scored by a model that never saw its conversation; 5,882 messages in total, 10 conversations.
Seeds: 5 for MLP and GRU arms; 1 run for ridge and length (deterministic). Inner selection on 4 inner conversation pairs inside each training pool (grid: ridge alpha 1 or 10; MLP hidden 32 or 64, weight decay 1e-3 or 1e-2; GRU hidden 32).
Pooled numbers are means over seeds; sd = standard deviation over seeds.

### 13.1 Pooled metrics (all 5 folds)
| Arm | ρ(A2) same-source | sd | ρ(B2) independent | sd | ρ(A2) given length | AUC cited≥1 | AP cited≥1 (random = 0.243) | Accuracy at cut | Balanced accuracy at cut | Majority accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| length_only (control) | 0.3480 | — | 0.5208 | — | n/a | 0.7279 | 0.4595 | 0.7402 | 0.6471 | 0.7569 |
| ridge_A2 (control, 1 run) | 0.4262 | — | 0.5503 | — | 0.2704 | 0.7809 | 0.5176 | 0.7698 | 0.6873 | 0.7569 |
| mlp_A2 (unweighted) | 0.4015 | 0.0118 | 0.4870 | 0.0044 | 0.2780 | 0.7652 | 0.4945 | 0.7570 | 0.6698 | 0.7569 |
| mlp_A2_wtd (class-weighted) | 0.3911 | 0.0052 | 0.4905 | 0.0115 | 0.2643 | 0.7584 | 0.4890 | 0.7537 | 0.6654 | 0.7569 |
| mlp_bce_wtd (binary target, weighted) | 0.4075 | 0.0045 | 0.4984 | 0.0079 | 0.2748 | 0.7690 | 0.4951 | 0.7591 | 0.6727 | 0.7569 |
| gru_A2_wtd (causal GRU) | 0.0725 | 0.1220 | 0.1216 | 0.1437 | 0.0258 | 0.5473 | 0.2827 | 0.6526 | 0.5280 | 0.7569 |

Reading the cut columns: "accuracy at cut" predicts the top 24.3% of messages as cited. Plain accuracy only looks good because 75.7% of messages are never cited (majority accuracy). Balanced accuracy averages the hit rate on cited and uncited messages; 0.50 is chance.

### 13.2 Causal percentile (same models, percentile among earlier messages of the same conversation)
| Arm | ρ(A2) global | ρ(A2) percentile | Change | ρ(B2) percentile |
|---|---|---|---|---|
| length_only | 0.3480 | 0.3563 | +0.008 | 0.5176 |
| ridge_A2 | 0.4262 | 0.4321 | +0.006 | 0.5617 |
| mlp_A2 | 0.4015 | 0.4101 | +0.009 | 0.5135 |
| mlp_A2_wtd | 0.3911 | 0.3955 | +0.004 | 0.5048 |
| mlp_bce_wtd | 0.4075 | 0.4120 | +0.005 | 0.5097 |
| gru_A2_wtd | 0.0725 | 0.0899 | +0.017 | 0.1344 |

### 13.3 Overfitting (ρ(A2): train pool vs held-out pair, mean over folds and seeds)
| Arm | Train ρ | Test ρ | Gap (mean) | Gap (max over folds/seeds) |
|---|---|---|---|---|
| length_only | 0.3480 | 0.3478 | 0.0002 | 0.0534 |
| ridge_A2 | 0.4954 | 0.4304 | 0.0650 | 0.1130 |
| mlp_A2 | 0.5522 | 0.4107 | 0.1415 | 0.2008 |
| mlp_A2_wtd | 0.5101 | 0.3962 | 0.1139 | 0.1709 |
| mlp_bce_wtd | 0.5219 | 0.4117 | 0.1101 | 0.1726 |
| gru_A2_wtd | 0.1059 | 0.0785 | 0.0274 | 0.1587 |

### 13.4 Paired tests (cluster bootstrap over the 10 conversations, N_BOOT = 1000; margin vs best control = ridge_A2)
| Arm | Margin ρ(A2) | 95% CI | Folds at or above control | Partial ρ(A2 given length) | Partial CI | Proposed T2 verdict |
|---|---|---|---|---|---|---|
| mlp_A2 | −0.0163 | −0.0296 to −0.0063 | 1 of 5 | 0.2855 | 0.2336 to 0.3335 | FAIL |
| mlp_A2_wtd | −0.0292 | −0.0417 to −0.0214 | 0 of 5 | 0.2695 | 0.2179 to 0.3186 | FAIL |
| mlp_bce_wtd | −0.0166 | −0.0343 to +0.0009 | 1 of 5 | 0.2768 | 0.2303 to 0.3192 | FAIL |
| gru_A2_wtd | −0.2524 | −0.2949 to −0.2144 | 0 of 5 | 0.0668 | 0.0288 to 0.1109 | FAIL |

Note: the partial numbers in 13.4 are paired-bootstrap values from the cell (seed-averaged scores). They differ slightly from the seed means in 13.1 because they are computed on the seed-averaged scores.

### 13.5 Decisions the user asked for
| Question | Result |
|---|---|
| Does class weighting help the A2 target? | No. Weighted minus unweighted: ρ(A2) −0.0129 (CI −0.0195 to −0.0055); AP 0.4890 vs 0.4945. Weighting slightly hurts. |
| Does the causal percentile help? | Slightly, +0.004 to +0.009 for the MLP and ridge arms. Small. |
| Does the scorer carry signal beyond length? | Yes. Partial ρ(A2 given length) 0.26–0.29 for the MLP and ridge arms; the length-only partial is not applicable. |
| Does any learned arm beat the best control? | No. None passes the proposed T2 rule. The best control, ridge_A2 (with length as input), is stronger than every learned arm. |

### 13.6 Saved heads (trained on all 10 conversations; for reuse only, not a test number; not validated as better than ridge)
| File | Architecture | Epochs | Bytes | SHA-256 (first 16) |
|---|---|---|---|---|
| models/scorer/mlp_A2.pt | MLP 385→64→1 | 10 | 101,331 | 1ed43b137b4fbdcf |
| models/scorer/mlp_A2_wtd.pt | MLP 385→64→1, weighted | 10 | 101,563 | f294b1a12209232a |
| models/scorer/mlp_bce_wtd.pt | MLP 385→64→1, binary weighted | 26 | 101,573 | 63468e7e2af569fd |
| models/scorer/gru_A2_wtd.pt | causal GRU 385→32 | 22 | 164,089 | 4fcaa854e5ee5bda |

### 13.7 Comparison with earlier numbers (for the "why")
- Earlier bake-off (section 5): MLP ρ 0.3990 beat ridge 0.3603, but ridge there did NOT get the length input. In this round ridge gets length, and it reaches 0.4262. The earlier "MLP beats ridge" is therefore most likely the length input, not the MLP.
- Local TF-IDF proxy (section 10.2, ridge on A2): ρ(A2) 0.473 with word features vs 0.426 with frozen MiniLM here (same ridge, same folds, same label). Frozen MiniLM does not beat simple word features on this label. Caveat: the proxy used test-pair choices for C and is not a clean selection.

### 13.8 Test size and legitimacy
- Test data: all 5,882 messages and all 10 conversations, in 5 folds. This is the whole dataset; no more labelled data exists.
- Statistics: the bootstrap resamples the 10 conversations. Ten clusters is a thin basis for confidence intervals, so the CIs are rough. Treat them as indicative.
- The number of answerable probes is 1,535 for the retrieval tests (not part of this round).
