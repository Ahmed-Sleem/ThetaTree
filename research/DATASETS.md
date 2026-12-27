# Datasets for ThetaTree (download-tested 2026-12-27)

**Sandbox limit:** only github.com, codeload.github.com, api.github.com, pypi.org, npm are reachable.
HuggingFace and Google Drive are **blocked**. So any dataset must come from a GitHub repo, or be fetched from Kaggle with internet on.

Forget distance needs: (a) multi-turn history, (b) probe questions, (c) **turn-level evidence labels** so distance = turns between evidence and probe.

| Dataset | Venue | Where data lives | Downloadable here? | Size / shape | Evidence labels | Verdict |
|---|---|---|---|---|---|---|
| **LoCoMo** | ACL 2024 (2402.17753) | GitHub `snap-research/locomo` → `data/locomo10.json` | **Yes (tested)** | 10 conversations, 1,986 QA; categories 1:282, 2:321, 3:96, 4:841, 5:446 | `evidence` = dia_ids like `D1:3` | **Use first.** Small, fits T4×2 easily. Check license (non-commercial wording seen in a third-party repo). |
| **BEAM** | ICLR 2026 (2510.27246) | GitHub `mohammadtavakoli78/BEAM` (692 MB, data included) | **Yes (tested)** | 100 chats (paper: 128K 20, 500K 35, 1M 35, 10M 10); 2,000 probes, 10 abilities incl. contradiction resolution, event ordering | `conversation_references: chat_id` on probes; turn `id`/`index` | **Use second**, for scale (128K/500K) and harder abilities. We only saw the 100K and 500K folders in the tarball, so verify 1M/10M are in-repo. |
| **LongMemEval** | ICLR 2025 (2410.10813) | HuggingFace `xiaowu0162/longmemeval-cleaned`. Not on GitHub. | **No** (HF blocked) | 500 Q; `_s` ~115K tokens (~40 sessions); `_oracle` = evidence only | `answer_session_ids`, `has_answer` per turn | **Main target** once data is reachable. Run download from a Kaggle notebook with internet on, or pre-download and upload as a Kaggle dataset. |
| **MemoryAgentBench** | ICLR 2026 | GitHub code only; data mostly HF | Code yes, data no | Incremental multi-turn; accurate retrieval, conflict resolution, long-range understanding | Per-task metrics | Secondary. Useful for "inject once, query many" design. |
| MemoryArena | ICML 2026 | (not checked) | — | Interdependent agentic multi-session tasks | — | Later: tests memory *used for action*. |

## Plan
1. **LoCoMo** = first dataset (build pipeline + r labels + forget curve on it).
2. **LongMemEval** = main benchmark for the paper once accessible (from Kaggle).
3. **BEAM 100K/500K** = scale and robustness check.

## How r labels come from these datasets (no LLM labelling needed)
For each message `i`, define the usefulness target
`r_i = mean over probes q of [ i in evidence(q) ] * w(distance(i, q))`,
i.e. how often and how far ahead this message is needed. Normalize to [0, 1].
Ablation to rule out a recency leak: compare `r` vs a pure recency score on the same probes.

Fetch: `bash scripts/fetch_datasets.sh locomo` (or `beam`, `all`). Output goes to `data/` (gitignored).
