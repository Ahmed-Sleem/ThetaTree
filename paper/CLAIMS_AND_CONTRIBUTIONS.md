# Claims and contributions (paper working file)

Purpose: one place for every claim the paper may make, what supports it, and what is still missing.
Status words: **SUPPORTED** (artifact exists and is checked), **PENDING** (needs an experiment), **DROPPED** (we no longer claim it).
Do not write a claim in the paper unless its status is SUPPORTED or its experiment is named here.

## 1. Contributions (what we deliver)

### C1 — An open per-message r-label dataset for LoCoMo (SUPPORTED)
- **What:** per-message labels for all 10 LoCoMo conversations: 5,882 messages, 1,986 questions, 2,820 evidence references.
- **Two scores per message:** A (evidence-based future usefulness, distance-weighted) and B (overview-ness, hand-labelled with rubric R1, levels 1–5).
- **Probe table:** each question with its evidence messages and their ages, and a probe type (answerable / adversarial / no evidence).
- **Split:** train 6 conversations, dev 2, test 2 (PROPOSED in v1.0).
- **Where:** `datasets/thetatree-locomo-r/` (README = datacard; CHANGELOG; `scripts/build_locomo_r_dataset.py` recomputes and checks everything).
- **Checked:** A recomputed from the raw file and matched exactly after one correction (conv-50 duplicate). Totals match: 5,882 / 1,986 / 2,820 / 4 without evidence / 446 adversarial.
- **Licence:** CC BY-NC 4.0, inherited from LoCoMo. The LoCoMo text is not redistributed.

### C2 — A reproducible evidence-to-label rule (SUPPORTED)
- Rule R1-E turns the raw LoCoMo evidence strings (with typos, compound entries, and unresolvable ids) into a fixed set of references.
- Every change is logged (`research/DATASET_ISSUES.md`, `process/worksheets/`, `CHANGELOG.md`).
- The build script fails on any undocumented unresolved id.

### C3 — A forgetting-distance formulation over LoCoMo probes (PENDING: needs the curve)
- Forget distance = the largest evidence age at which answer accuracy stays above a threshold fixed before running (proposed: half of the near-age accuracy).
- Needs: reader model, judge, token budget, and per-age-bucket accuracy. None of these is run yet.

## 2. Claims about the dataset (SUPPORTED unless marked)

| # | claim | evidence in repo | status |
|---|---|---|---|
| D1 | The dataset covers all 10 LoCoMo conversations and every message in them. | `messages.csv`, build totals | SUPPORTED |
| D2 | Score A recomputes exactly from the raw LoCoMo evidence under rule R1-E. | build script, `--check` | SUPPORTED |
| D3 | Score A is biased toward older messages, because all probes are asked at the end. | definition in README; age column in `probes.csv` | SUPPORTED (a stated limit, not a result) |
| D4 | Score B is skewed: 67% of messages are level 1. | `messages.csv` | SUPPORTED |
| D5 | Score B has a documented reliability weakness: calibration gate R2 scored 21/30 against the key (limit 4), and the gate was waived. | `process/calibration/`, `research/DECISIONS.md` D9 | SUPPORTED; report it, do not hide it |
| D6 | Near-age probes are sparse: 207 citations fall in ages 0–49, against 920 at 400+. | `probes.csv` | SUPPORTED |
| D7 | 446 probes are adversarial (category 5) and 4 have no evidence. | `probes.csv` | SUPPORTED |
| D8 | The data is scored by a single labelling agent, not by several annotators. No inter-annotator agreement is reported. | `process/REPORT.md` | SUPPORTED; state as a limit |

## 3. Claims about the method (ALL PENDING — nothing is tested yet)

Every method claim below must be tested before it goes in the paper. The test named for each is the one that decides it.

| # | claim (to be tested) | test that decides it | rival it must beat |
|---|---|---|---|
| M1 | The trained embedder's angle θ retrieves messages that share evidence better than an off-the-shelf sentence embedder. | recall@k of evidence per probe, using cosine on θ only | off-the-shelf sentence embedder |
| M2 | θ is stable across random seeds (stable-sphere method). | angular agreement across seeds | unstable baseline embedder |
| M3 | The radius r predicts future usefulness (score A) on held-out conversations. | Spearman / AUC of r vs A on the test split | recency, length, centrality, shuffled r |
| M4 | r carries information beyond recency. | partial correlation of r with A, controlling for age | recency-only score |
| M5 | The sphere window keeps usable answers at larger evidence ages than flat recent-history context at the same token budget (forget distance). | accuracy vs evidence age at fixed budget, test split | flat full history cut to budget; recent-window |
| M6 | The hybrid retrieval variant (G3) beats the simpler variants (G1, G2, G4, G5, G7) on forget distance. | same curve, all variants, decided on dev and reported on test | G2 angular-only and G4 recency (baselines) |
| M7 | The method beats a RAPTOR-style collapsed tree at equal budget. | same curve | RAPTOR-style tree (we implement a simplified version) |
| M8 | Improvement holds at equal token budget, not because the method uses more context. | budget matched for every method | all baselines |

Notes for the paper:
- RAPTOR's own ablation shows a small gap between its clustering tree and a recency-based contiguous tree (56.6% vs 55.8% on QuALITY). So M7 needs a clear margin, not just a positive difference.
- Memory-benchmark results report end-to-end answer accuracy and retrieval recall separately. We must do the same, with reader model, judge, and budget fixed and reported.
- The FAMA metric (ACL 2026 Findings) penalises stale memory. LoCoMo has no fact updates, so FAMA cannot be applied to LoCoMo. It is a candidate for a second dataset (LongMemEval knowledge-update subset).

## 4. Threats to validity (state these in the paper)

1. **Single labeller.** Score B was produced by one agent following a rubric. Calibration was 21/30, and the gate was waived.
2. **Score A is age-confounded** by design (all probes at the end).
3. **Simulated conversations.** LoCoMo is LLM-generated, not real user data.
4. **Compute.** The reader and judge must run locally on T4×2 (the sandbox cannot reach LLM APIs).
5. **Benchmark leakage risk.** Our labels are derived from LoCoMo's evidence annotations. Any test that uses score A on LoCoMo must hold out conversations (the split).

## 5. Open items before submission

- [ ] Approve the split (train / dev / test).
- [ ] Choose the reader model and judge (local, fits T4×2).
- [ ] Implement the trained embedder and the sphere index (`thetatree` package).
- [ ] Run M1–M8 in the order above, on the split.
- [ ] Check LoCoMo's terms for any additional restriction on derived datasets.
