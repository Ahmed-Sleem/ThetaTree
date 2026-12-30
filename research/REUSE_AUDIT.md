# Reuse audit — what we can take, what we must not

Checked 2026-12-28. Sources were downloaded with `codeload.github.com` (allowed). Licence read from each repo's LICENSE file. Rule: **reuse code only where the licence allows it; otherwise re-implement from the written method and cite.**

| Candidate | Licence | What it gives us | Decision |
|---|---|---|---|
| **LongMemEval** (`xiaowu0162/LongMemEval`) | MIT | `src/retrieval/eval_utils.py`: `recall_any`, `recall_all`, `ndcg` at session and turn granularity; `src/evaluation/evaluate_qa.py`: GPT-4o judge prompts per ability | **Reuse** the retrieval metric functions (small, MIT, attribution in the file header). Judge prompts: reuse the wording; the judge model must be local (see D17). |
| **RAPTOR** (`parthsarthi03/raptor`) | MIT | Full tree builder (`tree_builder.py`, `cluster_tree_builder.py`), collapsed-tree retrieval (`tree_retriever.py`), SBERT embedding option (`EmbeddingModels.py`) | **Reuse as the M7 baseline**, unchanged in logic, behind our `Embedder` interface. Its summaries call an LLM (gpt-3.5 in the paper); we must swap in a local model. Attribution needed (D19). |
| **LoCoMo** (`snap-research/locomo`) | **CC BY-NC 4.0** (LICENSE.txt) | `task_eval/evaluation.py`: token F1, category rules, adversarial check; data `locomo10.json` | **Do not copy code** into an MIT package (non-commercial term would attach). **Re-implement** the F1 and category rules from the written description; **fetch** `locomo10.json` at run time and do not commit it. Our derived labels are already in the repo under the same CC BY-NC 4.0 term. |
| **Stable-sphere embeddings** (`Ahmed-Sleem/stable-sphere-embeddings`) | unknown | Temperature exchange-rate method for seed-stable θ (step 6) | **Blocked.** Repo returns 404 under this name. Need the correct URL (D20). Until then, the method is taken from the paper notes in `SOURCE_PAPER_NOTES.md` only. |
| **MemoryAgentBench** (`HUST-AI-HYZ/MemoryAgentBench`) | not checked | Incremental chunk protocol, AR/TTL/LRU/CR framing | **Protocol only** (we feed messages in order). Check its licence before any code reuse. |
| **Memora / FAMA** (`geniesinc/Memora`) | not checked | FAMA formula and multi-judge majority vote | **Not used on LoCoMo** (no knowledge updates). Formula kept for a later dataset if D21 changes. |
| **ByteRover** | paper (arXiv 2604.01599) | a number to compare against (96.1% LoCoMo) | **Comparison only.** Their judge and harness differ from ours; see `EVAL_PROTOCOLS.md` §3. |
| **Sentence-transformers MiniLM** | check model licence at step 3 | off-the-shelf embedder baseline | **Reuse** via the `Embedder` interface (no custom model yet). |

Things we will write ourselves (true gaps, step 3–4): the archive and `add`, the angle and radius handling, the G1–G7 window builders, the forget-curve harness, and the Kaggle runner. Each one is checked against the reuse ladder first (is there an existing function in RAPTOR, LongMemEval or sentence-transformers?).

Open: the pip package for the embedder and the Kaggle runtime (`transformers`, `sentence-transformers`, `faiss`) are already on Kaggle or pip-installable; confirm versions at step 2.
