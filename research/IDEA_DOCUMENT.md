# ThetaTree — Idea Document (living doc; updated as the idea changes)

> **Status:** v2 — rewritten from the original Phase-2 draft (`theta tree 2.pdf`) to match the refined spec from the author. This file is the **single source of truth for "the idea."** Edit it whenever the idea changes.
> Companions: `BACKGROUND_RESEARCH.md` (Q1-filtered literature), `SOURCE_PAPER_NOTES.md` (our stable-sphere paper), `IDEA_ASSESSMENT.md` (honest novelty/quality review).
> Prior draft preserved at `workspace/attachments/theta tree 2.pdf`.

## 0. One-paragraph idea
We store an LLM agent's **working context as points in a sphere**, not as a flat sequential transcript. Each message is embedded by an **embedding model trained for the task only**, placed at an **angle θ = what the message is about** and a **continuous radius r = how abstract / important / recent it is** (no fixed hierarchy, no discrete levels). When the agent starts a task, instead of feeding the raw transcript, we **build a context window from the sphere** — choosing points by their angle and radius. This is **not RAG**: we are not retrieving external documents; we are managing the agent's *own* lived context as a geometric memory that can be searched by similarity. The headline question we measure is the **"forget distance"** — how far back (turns / tokens / angle) a fact can sit and still be recalled — and we show the sphere representation improves that distance vs a normal sequential context and vs rival memory systems.

## 1. Core design (fixed so far)
- **Unit = message → point.** Each incoming message (or a 3–5-message window for chat noise) is embedded → a unit vector `u` (its **direction = θ**, the topic) and assigned a **continuous radius r**.
- **θ = topic / what-it-is-about**; **r = abstraction / importance / recency** (continuous, NOT discrete levels). Detail sits near the origin (small r); summaries / rules / purpose sit far out (large r).
- **No hierarchy.** Unlike RAPTOR / MemTree (trees, levels, splits), every point lives in one shared (θ, r) space; "level" is just where r happens to land.
- **Embedder is task-trained.** We train (or fine-tune) the embedding model **for the task only** (not a generic off-the-shelf encoder). Link to our stable-sphere paper: set its contrastive temperature via the exchange-rate method so θ is **seed-stable**, and train on (message, message) co-reference pairs mined from the dataset (two messages about the same entity/fact = same angle).
- **Raw archive kept (lossless).** Points are never deleted; only r may change. Provenance / pointers preserved so any claim traces to source.
- **Not RAG.** The sphere holds the agent's own context. Similarity search is the *mechanism* for reading it back, but the contribution is the **representation + the start-task window builder**, not document retrieval.

## 2. Hardware & engineering plan
- **Hardware:** Kaggle **T4 × 2** (fixed budget). Everything must fit: small embedder (MiniLM-scale, ≤0.5B), small LLM for any generation (Qwen2.5-0.5B–3B), runs ≤30–60 min.
- **Repo as a framework.** The method lives in this repo as an **importable package** (e.g. `thetatree/`) with a clean API:
  - `MemorySphere.add(message)` → embeds, assigns (θ, r), appends to archive.
  - `MemorySphere.build_window(task)` → returns the context window via the chosen start strategy (§4).
  - `MemorySphere.recall(query)` → similarity lookup over the sphere.
  So anyone can import it from a Kaggle notebook.
- **Kaggle import.** Provide a notebook that clones/imports the package, loads the dataset, trains the embedder, runs the eval, and logs the forget-distance curve.

## 3. Dataset & the "forget distance" metric
- **Why a dataset:** we need a multi-turn / multi-session corpus where **old facts must be recalled later**, so we can measure at what distance the model forgets.
- **Proposed primary — LongMemEval** (ICLR 2025; HuggingFace; ~500 Q; ~115K-token histories; has *knowledge-update* + *temporal* subsets — ideal for "forget distance" of changed/old facts). Subsample to a T4×2-friendly size.
- **Proposed secondary:** **LoCoMo** (ACL 2024; multi-session dialogue, temporal/multi-hop) for cross-check; **AgentMemBench** (2608.00009) harness for the "summaries collapse at long range" angle; optionally **Memora** (2026) + its **FAMA** forgetting-aware metric for explicit forget-measurement.
- **Forget-distance definition (proposed):** for a target old fact at "distance" `d` from the current task (`d` = turns-ago, or tokens-ago, or angular distance in the sphere), measure recall / FAMA as a function of `d`. Plot the **forgetting curve**; "forget distance" = the `d` at which recall drops below a threshold (e.g. 50%, or the rival's level). **Hypothesis:** sphere context raises this distance vs flat context.

## 4. THE GAP — how the model starts a task (open; resolve empirically)
The unfilled choice: **when the agent begins a task, how do we build the context window from the sphere?** The context is no longer sequential, so we must choose which points to load. We will try several and pick the best on the forget-distance metric:

- **G1 — Overview-first (greatest r → smallest r).** Load highest-radius points (purpose/rules/overview) first, then progressively finer detail until budget fills. Mirrors a human briefing and the *attention-sink* finding (models park residual attention on structural anchors). Simple, robust **default**.
- **G2 — Similarity / angular-nearest.** Embed the task (user message) → task angle θ_q; load points nearest θ_q first, regardless of r. Best when the task is about a specific past topic. Simplest "search the sphere" **baseline**.
- **G3 — Hybrid foveated (recommended default).** Anchors = top-r points (always included); then angular-nearest points within budget, with a radius floor that *rises* as angular distance grows (near θ_q show all r; far away show only high r). The polar "view": sharp near the task, blurry far away, anchors everywhere.
- **G4 — Recency-weighted.** Load most-recent first, then sphere. **Control** — the whole point is to escape pure recency, but include it.
- **G5 — Multi-angle (G3 + several θ_q).** Cluster recent context into 2–3 task angles, load near each; handles multi-topic tasks.
- **G6 — Model-asks (learned).** Show anchors + a table-of-contents (one line per angular region); the model requests the regions it needs; we fetch them. Most expressive, costs one extra call.
- **G7 — Forgetting-aware (couples to our metric).** Use the measured forget-distance curve to set, per task, an angular+temporal "still-remembered" radius; load only points inside it.

**Recommendation:** implement **G3** as the proposed method, **G2 + G4** as baselines; add G1/G5/G6/G7 as ablations. Decide by the numbers, not by debate.

### 4b. Retrieval pipeline (D4 in `DECISIONS.md`) — each stage swappable
1. **Embed task → θ_q.** The trained embedder gives the task's direction.
2. **Anchors:** always load the top-r items, so the overview is never lost. (Cheap, fixed budget share.)
3. **Angular fill:** with the remaining budget, load items whose θ is nearest θ_q by cosine.
4. **Distance floor (foveated):** for older turns, keep only items with r ≥ floor(age); the floor rises with age. Near = detail, far = overview only.
5. **Order + pack:** sort the chosen items back into time order and pack to the token budget.

Variants to try: anchor share (0%, 20%, 50%), fill metric (cosine vs. cosine×r), floor shape (linear vs. step). Each variant is a config, not a new method.

## 5. Evaluation & rivals
- **Vs normal models:** same LLM with (a) full/truncated sequential context, (b) recency-window (StreamingLLM-style sinks+window). Measure the forget-distance curve + accuracy.
- **Vs rival memory systems:** flat dense RAG over the raw archive (the "fatal experiment"), RAPTOR-style collapsed retrieval, MemGPT/Letta paging; cite ByteRover / MIRIX numbers from literature as external rivals. **Our geometry must beat or match these at equal token budget.**
- **Vs our own ablations:** angle-only (r ignored), radius-only (θ ignored) — to prove each axis earns its place.
- **Metrics:** forget-distance curve, recall@distance, FAMA-style forgetting penalty, token cost, latency.

## 6. Cutting-edge landscape we must differentiate from (2025–2026)
- **KV-cache eviction** (StreamingLLM/sinks ICLR'24, H2O NeurIPS'23, SnapKV, PyramidKV, CAKE 2025, Quest ICML'24): token-level efficiency *inside* the model — a different layer; cite as related, not competitor.
- **Context compression** (LLMLingua-2, ATACompressor SIGIR-AP'25, LCLM 2026, Context Codec 2026, **Context Bookmarking** Dec'26 recoverable compression via pointers): rivals on the "shrink context" axis; CB's deterministic pointers ≈ our lossless archive.
- **Forgetting-aware memory** (Memora 2026 + **FAMA**, FadeMem, STALE, PersistBench): the field is moving to *forgetting* as the metric — exactly our forget-distance thesis; adopt FAMA and beat shallow-recall baselines.
- **Test-Time Training** (TTT-E2E 2026, In-Place TTT ICLR'26): alternative "compress context into weights" route — a philosophical cousin; we contrast geometric memory vs weight update.
- **Memory often doesn't help** (DejaVuBench, Supersede, AMA-Bench): we must prove *where* the sphere wins (old-fact recall at distance), not assume it.
- **Our anchor differentiators:** (1) the sphere makes "forget distance" and "abstraction" first-class geometric quantities; (2) task-trained embedder (stable-sphere method) → seed-stable θ; (3) continuous radius as a decay/importance axis none of the above treats geometrically.

## 7. Open questions / next steps
1. Lock dataset + subsample size for T4×2.
2. Lock embedder (MiniLM fine-tune vs small trained) + training pairs (co-reference mining from dataset).
3. Implement `thetatree/` package + Kaggle notebook.
4. Resolve the GAP (§4) by running G1–G7 on the forget-distance metric; pick best.
5. Run vs normal models + rivals at equal budget.

## 8. Honest watch-items (from `IDEA_ASSESSMENT.md`)
- The polar representation's *parts* are not novel (cosine retrieval is standard; Poincaré already did radius=hierarchy). The defensible novel core is the **view operator + lossless invariant + cross-system failure decomposition + the forget-distance metric**.
- The central risk remains: if the sphere window ≈ RAPTOR ≈ flat RAG at equal tokens, the geometry is decoration. **The forget-distance experiment is the existence proof** — run it before writing.
- Confront Poincaré head-on in Related Work.
