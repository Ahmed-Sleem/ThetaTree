# Decisions Log (append-only; newest at bottom)

Each entry: date · decision · why · status.

## D1 · 2026-12-23 · ThetaTree = agent-context memory in a sphere, NOT RAG
- Stores the agent's own messages (embedded, similarity-searchable), not external documents.
- Status: active.

## D2 · 2026-12-23 · Embedder trained for this task only
- Use the stable-sphere temperature exchange-rate method for seed-stable θ.
- Status: active. Not yet trained.

## D3 · 2026-12-23 · Radius r is continuous (no hierarchy/levels)
- r = overview/importance score in [0, 1].
- Status: active.

## D4 · 2026-12-27 · Retrieval is a pipeline of swappable stages
Stages, each a separate function so variants can be tried and compared:
1. **Embed task** → θ_q.
2. **Anchors:** always load the top-r items (overview is never lost).
3. **Angular fill:** with the remaining token budget, load items whose θ is nearest θ_q (cosine).
4. **Distance floor (foveated):** for older turns, keep only items whose r ≥ floor(age); the floor rises with age. Near turns keep detail, far turns keep overviews.
5. **Order + pack:** sort chosen items back into time order and pack into the token budget.
- Variants (G1–G7 in IDEA_DOCUMENT §4) = different settings or stage choices. Pick by forget-distance numbers.
- Status: active. Not implemented.

## D5 · 2026-12-27 · Datasets: LoCoMo first, LongMemEval main, BEAM for scale
- Only GitHub/PyPI/npm are reachable here. HuggingFace is blocked.
- Details in `research/DATASETS.md`.
- Status: active. LoCoMo download tested OK.

## D6 · 2026-12-27 · r label = evidence-based usefulness across distance
- `r_i = mean_q [i ∈ evidence(q)] · w(distance)`, normalized to [0, 1]. No LLM labelling.
- Must beat a pure recency score on the same probes, or r is just recency.
- Status: proposed, awaiting user confirmation (asked in previous turn).

## D7 · 2026-12-27 · Data stays out of Git
- `data/`, `outputs/`, `runs/` are gitignored. Fetch via `scripts/fetch_datasets.sh`.
- Status: active.
