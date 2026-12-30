# How similar work tests itself (for comparison)

Checked 2026-12-28 with web search (sources cited inline). Purpose: know what each paper measures, so our numbers can be compared on the same terms, or the difference stated.

## 1. The question each paper answers
| Work | Asks | Data | Main metric |
|---|---|---|---|
| **LoCoMo** (ACL 2024) | Can a chat agent answer questions over long multi-session dialogues? | 10 conversations, 1,986 questions in 5 categories (1 multi-hop, 2 temporal, 3 open-domain, 4 single-hop, 5 adversarial) | F1 per category; adversarial scored as abstention; evidence recall |
| **LongMemEval** (ICLR 2025) | Can a chat assistant recall and update facts across ~115k-token histories? | 500 questions, 5 abilities (information extraction, multi-session, temporal, knowledge update, abstention) | QA accuracy with a GPT-4o judge (>97% agreement with humans, as the authors report); retrieval recall_any/recall_all and NDCG at session and turn level |
| **MemoryAgentBench** (ICLR 2026) | Which memory agents do four competencies: accurate retrieval, test-time learning, long-range understanding, conflict resolution? | Long-context sets cut into chunks and fed in order; plus EventQA and FactConsolidation | Substring EM, recall, classification accuracy, GPT-judged F1, latest-fact EM. Their finding: conflict-resolution scores stay low for all methods (none above 28% multi-hop) |
| **Memora / FAMA** (ACL 2026 Findings) | Does a personal agent forget what should be forgotten? | Simulated personas over weeks–quarters | FAMA = max(0, MPA − λ(1−FAA)), 3 judges by majority vote, 88.3% human agreement |
| **RAPTOR** (ICLR 2024) | Does a tree of summaries beat flat retrieval at equal context? | QuALITY (accuracy), QASPER (F1), NarrativeQA | Accuracy/F1 with a fixed token budget (collapsed tree, 2,000 tokens). Its ablation vs a contiguous, recency-based tree: 56.6% vs 55.8% on QuALITY |
| **ByteRover** (arXiv 2604.01599) | Is an agent-native tree memory state of the art? | LoCoMo, LongMemEval-S | LLM-as-judge accuracy, 96.1% LoCoMo (Gemini 3 Flash judge, their harness). Their LoCoMo scope is "4 categories, 1,982 questions", which does not match the 1,540 + 446 split in our data — must reconcile before comparing |
| **Lost in the Middle** (TACL 2024) | Does a model use information placed in the middle of a long input? | NaturalQuestions-Open, 10/20/30 documents, gold passage moved through the positions | Accuracy by gold position: U-shaped curve; GPT-3.5 at 20 docs: 75.8% (first) vs 53.8% (tenth) |

## 2. What the protocols have in common, and what we copy
- **Incremental feeding** (MemoryAgentBench): messages go in one by one, in order; the agent answers after all are in. We copy this.
- **Fixed token budget** (RAPTOR, LongMemEval): every method gets the same budget. We copy this and check it (contract I5, M8).
- **Recall reported apart from answer accuracy** (LongMemEval, MemoryAgentBench, our M1 vs M5). We copy this.
- **Judge is not the reader; judge agreement with humans is reported** (LongMemEval, Memora). We copy this, with a local judge (decision D17). We must measure our judge's agreement on a human-checked sample before using it.
- **Adversarial/abstention reported separately** (LoCoMo, ByteRover). We copy this.
- **Position sweep with fixed distractors** (Lost in the Middle). We adopt it as an optional control for the age curve, because in LoCoMo every question is asked at the end, so age is confounded with the data.

## 3. Where our numbers cannot be compared directly
- **LoCoMo totals:** ByteRover's "4 categories, 1,982 questions" does not match our 1,540 (categories 1–4) or 1,986 (all). Ask for or derive their exact scope before quoting.
- **Judges:** LongMemEval uses GPT-4o; ByteRover uses Gemini 3 Flash; we will use a local model on Kaggle. Scores with different judges are not directly comparable. We must say so.
- **Data version:** we use LoCoMo only (no LongMemEval or BEAM, decision of the user). No paper in the table above reports our exact measure (forget distance on LoCoMo probes at equal budget). So the claim we can make is about **our measure**, with the baselines run by us under the same conditions.
- **FAMA and conflict resolution:** cannot be measured on LoCoMo. Stated as a limit.

## 4. Platform limits that shape the test (checked 2026-12-28)
- Kaggle GPU: **T4 × 2 only**. The P100 was retired on 2026-09-15 (`workspace/prompts/03_research/EXPERIMENT_CODE_MASTER_RULES.md` §2.2 still lists it, so that file is out of date).
- About 30 GPU hours a week (floating; may be higher), 12-hour session cap, 20 GB disk in `/kaggle/working`, quota used per session clock-hour, phone verification required for GPU and internet.
- Quota resets Saturday 00:00 UTC. Queues can delay a session.
- Implication: a reader model of about 0.5–3 B parameters plus a judge must fit, and the whole forget curve must run within a few sessions. Estimates go in step 7.

## 5. Sources
- MemoryAgentBench, four competencies and protocol: arXiv 2507.05257 (v1 html), and the ICLR 2026 version.
- LongMemEval: arXiv 2410.10813; official repo `xiaowu0162/LongMemEval` (MIT).
- Memora and FAMA: arXiv 2604.20006; repo `geniesinc/Memora`.
- RAPTOR: arXiv 2401.18059; repo `parthsarthi03/raptor` (MIT).
- ByteRover: arXiv 2604.01599 (paper) and its benchmark notes.
- Lost in the Middle: arXiv 2307.03172; TACL 2024.
- Kaggle limits: Kaggle efficient-GPU docs (efficient GPU usage page); third-party summaries dated 2026-11 and 2026-12 (`fastero.com`, `miniaitools.com`) for the P100 retirement and quota values — confirm on the Kaggle page before the first run.
