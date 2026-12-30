# Attributions and reused material

This project reuses ideas, code and data from other work. Reuse policy: take anything from GitHub or the literature that is useful, as much as is needed, and credit it here. Code is reused only when its licence allows it. Otherwise the method is re-implemented from the written description.

| Item | Source | Licence | How it is used | Status |
|---|---|---|---|---|
| LongMemEval retrieval metrics (`recall_any`, `recall_all`, NDCG) | github.com/xiaowu0162/LongMemEval (ICLR 2025) | MIT | Metric functions reused for the retrieval tests | planned (step 5) |
| NavTree leaves-only tree rival (M2, D25) | arXiv:2610.06902 (paper method text; ancillary code exists, not used, see D53) | paper | Rival baseline re-implemented from the written method; no code copied | built (`thetatree/navtree.py`), not yet run on data |
| RAPTOR tree builder and collapsed-tree retrieval | github.com/parthsarthi03/raptor (ICLR 2024) | MIT | Rival baseline; summaries depend on D25 | planned (step 5) |
| LoCoMo dataset (`locomo10.json`) | github.com/snap-research/locomo (ACL 2024) | CC BY-NC 4.0 (recorded; GitHub API reports no SPDX licence, so verify before publishing) | Data only. Fetched at run time, not stored. Derived labels in `datasets/` use the same licence | in use |
| LoCoMo scoring method (token F1, category rules) | same repo, `task_eval/evaluation.py` | CC BY-NC 4.0 | Re-implemented from the written method; no code copied | planned |
| Stable-sphere method (temperature rule, PIP disagreement, replay floor, matched-drift control) | Sleem, Adly, Amer, Zaky, 2026 (the authors' own paper) | authors' own | Relevant parts only; source is `research/SOURCE_PAPER_NOTES.md` | planned (steps 3, 6) |
| "Lost in the Middle" position-sweep protocol | Liu et al., TACL 2024 (arXiv 2307.03172) | paper | Protocol idea (age sweep control) | planned |
| MemoryAgentBench incremental feeding protocol | github.com/HUST-AI-HYZ/MemoryAgentBench (ICLR 2026) | to check before code reuse | Protocol idea only | idea only |
| Memora / FAMA formula | github.com/geniesinc/Memora (ACL 2026 Findings) | to check before code reuse | Not used on LoCoMo (no knowledge updates) | not used |
| sentence-transformers / all-MiniLM-L6-v2 embedder | pip / Hugging Face | licence not yet checked on the model card (HF blocked in sandbox); check before publishing | Off-the-shelf embedder for M1 and M2 (run on Kaggle) | used (D54) |
| ByteRover | arXiv 2604.01599 | paper | Comparison number only (96.1% LoCoMo, their harness) | comparison only |
