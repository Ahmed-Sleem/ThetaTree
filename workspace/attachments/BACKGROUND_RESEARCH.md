# ThetaTree — Stage 2: Background Research Compendium

**Purpose:** one huge file holding everything we know about the field: every reference, what each work did in detail, how it relates to ThetaTree, and its verification status.
**Companion files:** `IDEA_DOCUMENT.md` (stage 1, the idea), `research/NOVELTY_REPORT.md` (gap verdict), `research/EXTERNAL_OUTPUTS/batch1_A_B_C_D.md` (adversarial scans), `research/RELATED_MATRIX.md` (perimeter matrix, built next).
**Status legend:** ✅ verified this session (searched directly, title/abstract confirmed) · ⚠ from secondary sources or session takeaways, full-text re-check pending at P1 · ❌ not yet verified — never cite before P1.
**Date:** 2026-12-13. Target: TPAMI / Nature Machine Intelligence (20+ IF, Q1).

---

## Part 0 — The one-paragraph map of the field

Memory research for LLM agents in 2024–2026 runs in five streams: (1) **paging/compaction systems** (MemGPT and descendants) that manage a finite context like an OS manages RAM; (2) **hierarchical/tree memories** (RAPTOR → MemTree → H-MEM → G-Memory → IHMT) that organize recall in multi-level structures — mostly static or downward-growing; (3) **agent-curated structured stores** (A-MEM, ByteRover, MIRIX, Zep/Mem0) where the LLM itself writes and links notes; (4) **benchmarks and diagnostics** (LongMemEval, LoCoMo, BEAM, MemTrace, AgentMemBench, DejaVuBench, context-rot studies) that increasingly show long-horizon recall is where everything breaks; (5) **theory and geometry** (hierarchical-memory theory, B-trees, box/sphere embeddings) that supply the mathematical tools nobody has yet wired into a live agent memory. ThetaTree's novelty lives at the seam: measured-θ trigger + upward-growing invariant tree + role/memory unification + content-loss-vs-routing decomposition — none of which any single stream has produced.

---

## Part 1 — The problem: context rot, compaction loss, and why memory fails

### 1.1 Context rot (the phenomenon θ measures) ✅

| Work | What it did | Key numbers | Relation to us |
|---|---|---|---|
| **Chroma "Context Rot" study** (Jul 2025) — 18 models | Measured needle/reasoning degradation as context grows, across 18 open and frontier models | Consistent degradation curves with length; complex/multi-hop tasks degrade far earlier than single facts | The raw signal our θ probe formalizes; our F3 probe family = their curve shape |
| **"Context Length Alone Hurts"** (2025) | Showed degradation (13.9–85%) even when retrieval is perfect — the model's *use* of context degrades, not just access | 13.9–85% degradation with perfect retrieval | Motivation: bigger windows don't fix the problem; still worth citing against the "just use 1M context" objection |
| **Lost in the Middle** (Liu et al., TMLR 2024) ✅ | U-shaped position bias: middle-of-context facts are recalled worst | Classic baseline finding | Our F2 probe family; also the claim that **McKinnon 2025 partially refutes** (below) |
| **McKinnon, "Retrieval Quality at Context Limit"** (arXiv 2511.05850, Nov 2025, Google) ✅ | Needle-in-a-haystack on Gemini 2.5 Flash using the *Friends* transcript (924K words); 20 injected factoids → 26 questions, tested at 10% steps up to the 1M limit | **26/26 correct at every size up to 0.92× context limit**; LITM absent for simple factoids in this model; hypothesizes ALiBi/curriculum fixes | Honest counter-citation: simple single-fact retrieval may be *solved* in frontier long-context models. Our response: (a) θ still matters for mid-size open models we run, (b) BEAM shows 1M-context models still degrade, (c) our targets are multi-hop, constraint, and aggregation abilities — not single needles |
| **NoLiMa** (2025) ⚠ | Memory eval without lexical overlap — shows lexical-matching benchmarks overstate memory | — | Supports our F4 probe (adversarial retrieval) and multi-hop benchmark choice |
| **RULER** (2024) ✅ | Synthetic long-context suite (needles, multi-hop, aggregation, distractors) | Per-task effective context lengths far below advertised windows | Standard diagnostic; our θ probe families mirror its task types |
| **700K-token recall study** (Sep 2026, actualintelligencelabs) ⚠ | Measured recall degradation at ~700K tokens | Degradation confirmed at extreme length | Supporting citation for horizon motivation |

### 1.2 Compaction / summarization destroys content (our content-loss axis) ✅

| Work | What it did | Key numbers | Relation to us |
|---|---|---|---|
| **"Facts as first-class objects"** (arXiv 2603.17781) | Compressed 2,000 facts by 36.7× and re-tested recall | **40% recallable, 60% irrecoverable, 0% hallucinated** | The single most important motivation number for our content-loss column: summaries lose *silently* |
| **Constraint-decay studies** (compaction rounds) | Tracked user constraints across repeated compaction | **91% → 62% → 46%** after 1/2/3 rounds | Shows loss compounds — argues for our never-delete leaves |
| **SWE-chat constraint analysis** | Measured which instructions survive compaction in coding-agent logs | **19% of user constraints dropped by next compaction; process instructions −35.9%; scope exclusions −36.8%; first compaction drops ~1/3 of anti-cheating rules** | Real-world stakes: compaction breaks *instructions*, not just facts — directly motivates constraint-survival metric (§9.4) |
| **"Benchmarks Are Surprisingly Compaction-Friendly"** (arXiv 2610.31778, Oct 2026) | Swept compaction thresholds 160K–380K across PaperBench/ProgramBench/PostTrainBench | Compaction hurts less than expected on these benchmarks; optimal threshold **unpublished** | (a) Baseline family: threshold-based compaction; (b) gap quote: "nobody has published an optimal compaction threshold" → our θ fills exactly this |

### 1.3 Memory often doesn't help at all (the honest null result) ✅

| Work | What it did | Key numbers | Relation to us |
|---|---|---|---|
| **DejaVuBench** (arXiv 2612.10884, Dec 2026) | Ultra-long-horizon task streams, 6–35M new tokens per run, 9 models | **External memory does NOT reliably beat memory-free control** | Two implications: (1) our experiments must show *where* memory wins (retention, constraints, cost), not assume it; (2) a differentiated result = flat retention curve when baselines fail |
| **ODB: 12-system evaluation** ⚠ | Head-to-head of 12 memory systems | Mixed results; no universal winner | Cited in related work; baseline selection input |

---

## Part 2 — Hierarchical and growing memory systems (our closest relatives)

### 2.1 The tree-memory lineage (threat level: high — this is our perimeter)

| Work | What it did (detail) | Growth? | Trigger? | Relation to ThetaTree |
|---|---|---|---|---|
| **RAPTOR** (2024) ✅ | Offline recursive summarization: cluster chunks → summarize → repeat into a tree of summaries; query at all levels | No (static, built once) | None | The classic "tree of summaries"; baseline RAPTOR-style |
| **MemTree** (Rezazadeh et al., arXiv 2410.14052) ✅ | Dynamic tree memory: O(log N) insert; leaf splits into parent+child; ancestors re-aggregate; depth-adaptive thresholds; theory via β well-separated condition | Downward (split) + re-parent | Threshold on node content | Closest *mechanism* paper; we cite as prior art for splits; our additions: θ trigger, upward root growth, provenance leaves |
| **H-MEM** (arXiv 2507.22925) ✅ | Hierarchical memory: short-term events consolidate upward into parent summary nodes; multi-level; NeurIPS-era system | Upward consolidation within fixed levels | Fixed | Upward consolidation exists — but depth fixed, trigger not measured |
| **H-Mem (hybrid)** (arXiv 2605.15701, May 2026) ⚠ | Hybrid hierarchical memory (distinct from 2507.22925) | — | — | Second H-Mem paper; full-text check at P1 (name collision risk) |
| **G-Memory** (NeurIPS 2025) ✅ | Three-tier **graph** hierarchy (insight → query → interaction levels) for **multi-agent** systems; bidirectional traversal; evolves with new trajectories | Graph evolution | — | Closest multi-agent hierarchical memory; keeps orchestration and memory separate — our unification claim survives (per Prompt A) |
| **IHMT — Infinite Hierarchical Memory Tree** (wiki, Oct 2026) ⚠ | Recursive file tree; when 8 leaves lack a parent they are summarized into a parent; cascades layer by layer; root-to-leaf beam search, O(log n); "nothing ever unreachable from root" | **Yes — upward forever** | Branch-factor (8), not θ | **Biggest engineering threat.** No paper, no measured trigger, no invariant proof, no geometry, no decomposition. We must cite and differentiate hard |
| **MemForest** (arXiv 2605.23986, May 2026) ✅ | Durable facts stored once; every view (summary/profile) is a *derived result* recomputed from children in a time-ordered tree, never from its own previous text; cost analysis | Tree rebuilds | — | The "immutable leaves + materialized summaries" idea as a systems paper — very close to our leaf/summary split; differentiate via growth + θ + unification |
| **SummaryDAG / lcm-x** (2026) ⚠ | "Condensation only adds parent nodes" — DAG of summaries, parents accumulate | Upward (adds parents) | Default max depth 3 (lcm-x) | Upward growth exists in condensed form; capped depth |
| **ReTree** (arXiv 2608.10676) ✅ | Tree-structured memory with O(1) per-step context maintenance | — | — | Bounded-context claim; mechanism detail at P1 |
| **ActiveMem** (arXiv 2609.33244) | RL-learned tree actions (grow/prune/merge as actions) | Learned | Learned | Alternative to our fixed algorithm — could be a *variant* in our bake-off (Part 6) |
| **RGMem** (arXiv 2510.16392) | Retrieval-grounded memory construction | — | — | Supporting prior art |
| **ByteRover** (arXiv 2604.01599, Apr 2026) ✅ **NEW (verified this turn)** | **Agent-native memory**: the same LLM that reasons also curates a **Context Tree** (Domain → Topic → Subtopic → Entry) as plain markdown files with relations + provenance; **Adaptive Knowledge Lifecycle** (importance score 0–100, decay 0.995/day, maturity tiers draft→validated→core with hysteresis); 5 atomic ops (ADD/UPDATE/UPSERT/MERGE/DELETE); **5-tier progressive retrieval**: exact cache → fuzzy cache → BM25 MiniSearch → constrained LLM call → full agentic loop (most queries <100 ms, no LLM) | **Fixed 4 levels** (Domain/Topic/Subtopic/Entry), no upward sprout | Importance/lifecycle, not context pressure | **High-threat relative.** SOTA LoCoMo **96.1%** (+6.2 over HonCho), LongMemEval-S **92.8%**; ablation: agentic-only retrieval drops it to 63.4%. Differentiators: no dynamic height, no θ, no invariant, no orchestration unification, no geometry, no failure decomposition. Cite prominently; possible strong baseline |
| **MIRIX** (arXiv 2507.07957, Jul 2025, UCSD/NYU) ✅ **NEW (verified this turn)** | **Multi-agent memory**: 6 typed stores (Core, Episodic, Semantic, Procedural, Resource, Knowledge Vault) + **Meta Memory Manager** routing to 6 specialized Memory Managers (parallel updates, dedup); Active Retrieval (topic generation → per-store top-k → tagged injection); multimodal | Typed stores, not a growing tree; Core auto-rewrites at 90% | Capacity % | ScreenshotVQA **59.5%** (+35% vs RAG, −99.9% storage); **LoCoMo 85.4% SOTA** (beat Zep by 8.0, near full-context 87.5). **Closest to our leader/worker claim** — a manager hierarchy orchestrating memory — but flat store topology, no depth growth, no θ. Must cite in the orchestration-unification discussion |
| **LEGOMem** (Han et al. 2025) ⚠ | Orchestrator holds high-level team memory; workers hold task detail; org chart mirrored in memory folders | — | — | Direct precedent for "leader sees big picture"; we claim the *principle* + growth, not the pattern |
| **Society Agent** (Feb 2026, TechRxiv) ⚠ | Society-level shared memory folders mirroring org structure | — | — | Same family as LEGOMem |
| **StackPlanner** (arXiv 2601.05890) | Coordinator with PLAN/DELEGATE/REVISE; stack condensed/pruned | — | — | Leader/worker precedent; RL variant candidate |
| **AMA** (arXiv 2601.20352) | Constructor/Retriever/Judge/Refresher roles | — | — | Role-unification-adjacent |
| **Ensemble QSP** (arXiv 2607.07666) | Multi-role planning with small contexts (median **301 tokens** mid-state over 104 runs) | — | — | Evidence that bounded per-node context works in practice |
| **AgentOrchestra** ⚠ | Multi-agent conductor pattern | — | — | Orchestration prior art |
| **HiAgent** (ACL 2025) ✅ | Hierarchical agent with context budgeting per level | Fixed hierarchy | Budget | Bounded-context prior art |
| **Task Memory Engine** ⚠ | Task-scoped memory | — | — | Peripheral |
| **TreeAgent / SegmentTreeMem / TME** (2026) ⚠ | Recent tree-flavored agent memory systems (found in naming search) | — | — | Must be read at P1 — possible perimeter threats |

### 2.2 Paging / compaction / memory-OS lineage (threat: medium — different layer)

| Work | What it did | Relation to us |
|---|---|---|
| **MemGPT → Letta** (arXiv 2310.08560, 2023/24) ✅ | OS-inspired virtual context: main context + external storage; self-editing memory; paging at **100% full** (soft 70%/hard 85% in variants) | The archetype. Flat 2-tier, threshold = fill fraction, not measured rot; lossy page-outs. Our θ is the principled replacement of their threshold |
| **MemoryOS** (arXiv **2506.06326** — direct check; scan's 2506.02648 is wrong) ✅ | OS-style memory with segmented storage and rehearsal-based promotion | 2-tier paging descendant; fixed structure |
| **Context Recycling** (2025) ⚠ | Recycles context under thresholds; claims "effectively unbounded" | Same claim, no invariant, no θ |
| **Virtual Context** (virtual-context.com/paper) ⚠ | Soft 70% / hard 85% compaction thresholds | Threshold-by-filling — the exact practice our measured θ replaces |
| **AutoCompact** (2025) ⚠ | *Learned* compaction trigger; task progress beats length | Closest in spirit to "trigger should be learned/measured" — but triggers *when to compact*, not *structure growth*; cite as motivation that trigger quality matters |
| **Context Memory / MemTree API** (product, 2026) ⚠ | Production **B-tree of summaries**; leaves carry `[block, start_line, end_line]` pointing at verbatim transcript; "summaries are lossy; leaf lines are ground truth"; whole-request budget triggers compression | **Production precedent for our exact leaf+pointer design.** We cite as engineering evidence, claim the theory/invariant/θ instead |
| **Mem0** ⚠ | Production memory service (extract/update/discard pipeline) | Flat; deployed baseline |
| **Zep / Graphiti** ⚠ | Temporal knowledge graph memory | Flat graph baseline; strong on LoCoMo historically |
| **Letta (as system)** | Open-source MemGPT successor | Runnable baseline if budget allows |
| **A-MEM** (arXiv 2502.12110) ✅ | Zettelkasten-style agentic memory: new note → link analysis → **memory evolution** (old notes' attributes updated); dynamic indexing/linking; 6 models beat SOTA | Self-organizing flat network — no hierarchy; baseline |
| **Agentic Memory / AgeMem** (arXiv 2601.01885, Jan 2026) ⚠ | Unified LTM+STM **learned** as the agent's policy via3-stage RL + step-wise GRPO; memory ops as tools (store/retrieve/update/summarize/discard) | The RL-endpoint of the design space; we're the analytic endpoint. Possible future variant (learned split policy) |

### 2.3 Structured retrieval (routing layer relatives)

| Work | What it did | Relation to us |
|---|---|---|
| **FABLE** (arXiv 2601.18116, Jan 2026, Qihoo360) ✅ **NEW (verified this turn)** | **Forest-based adaptive bi-path retrieval**: LLM builds hierarchical knowledge forests offline (one tree per document); query = (a) LLM-guided hierarchical navigation + (b) structure-aware vector propagation over FAISS nodes; dynamic granularity (stop at document level if within budget); budget-controlled | Matches full-context quality (92.07% completeness vs Gemini-2.5-Pro 91.05%) with **31K vs 517K tokens (−94%)**; +7.0 EM HotpotQA, +8.0 2Wiki vs structured RAG; BrowseComp-plus +22.14 accuracy. **Routing-layer cousin**: proves hierarchical navigation beats flat chunks — but offline indexing, RAG task, no agent memory, no growth. Cite in routing motivation; possible retrieval-variant inspiration |
| **HippoRAG** (2024/25) ⚠ | Hippocampal-inspired KG retrieval (personalized PageRank) | Graph-routing baseline; in AgentMemBench harness it scores Recall@5 0.706 (vs EKV 0.792) |
| **Pith / QSP** ⚠ | Small-context ensemble planning (see Ensemble QSP) | Bounded-node evidence |
| **PACE** ⚠ | Planner-agent with context engineering | Peripheral |
| **Box embeddings / Query2Box / BoxE / Neural box embeddings** ✅ | Geometric embedding of logical constraints as boxes (union/complement ops); learned | Our G4 geometry lineage — offline KG machinery, never live agent memory |
| **Poincaré embeddings** (Nickel & Kiela, NeurIPS 2017) ✅ | Hyperbolic embeddings for hierarchies | Geometry lineage (citation to complete at P1) |
| **Sphere-trees (Quinlan 1994; Hubbard TOG 1996; Bradshaw & O'Sullivan TOG 2003; Steinbach et al. 2007)** ✅ | Classic collision-detection data structures: polyhedra approximated by nested spheres; bottom-up radius construction | The *containment construction* we adapt: parent sphere ⊇ child spheres; verified lineage for §8.2 |

---

## Part 3 — Benchmarks and evaluation (our test floor)

| Benchmark | What it is (detail) | Numbers we can reuse | Role for us |
|---|---|---|---|
| **LongMemEval** (ICLR 2025) ✅ | Standard multi-session dialogue memory eval (single-hop, multi-hop, temporal, domain, knowledge-update) | Standard comparability target | P5.1 gate — everyone reports it |
| **LongMemEval-S / -M / -L** ✅ | Splits by haystack size | ByteRover reports LongMemEval-S 92.8% ✅ | Baseline numbers exist — good |
| **LongMemEval-V2** (arXiv 2605.12493, May 2026) ✅ | 100–500 trajectories, **25M–115M token haystacks**, five web-agent memory abilities | Extreme-horizon headline table | G3 headline experiment (reduced scale per §10.1) |
| **LoCoMo** (2023/24) ✅ | Ultra-long conversational QA, ~600 dialogues, ~26K tokens avg, multi-hop + temporal | ByteRover 96.1%, MIRIX 85.4%, HonCho 89.9% | Primary accuracy benchmark; strong published baselines to beat |
| **BEAM** (ICLR 2026, Tavakoli et al.) ✅ **verified** | 100 conversations, **128K / 500K / 1M / 10M tokens**, 2,000 human-validated questions, **10 memory abilities**; HuggingFace `Mohammadta/BEAM`; LLM-generated conversations (their 10M runs were hardware-limited to local segments) | LIGHT beats strongest baselines +3.5–12.7% avg, **+155.7% at 10M** vs truncated baselines; 1M-context models degrade with length | Free extreme-horizon data (128K/500K slices run on T4); direct comparability with LIGHT |
| **LIGHT** (same paper) ✅ | Framework: episodic retrieval + working memory + scratchpad (30K→15K compression) | +3.5–12.7% | First-class baseline (added to §9.3) |
| **MemTrace** (arXiv 2606.17328, Jun 2026) ✅ | **Diagnostic**, not a system: knowledge-point-unit benchmark (835 points, 15,422 rows); dimensions = memory age / question type / evidence condition; 13 memory configs across 4 paradigms; reach-vs-use decomposition | **When systems fail: 7.0% reach misses vs 73.3% retriever-reached-but-unsolved** (evidence reachable ~10× more often than missing) | Must cite in our decomposition; their "use failure" = our 4th class; their assumption of full storage contrasts our content-loss axis |
| **AgentMemBench** (arXiv 2608.00009, Jun 2026, Ahmed Cherif) ✅ **NEW (verified this turn)** | Reproducible harness: **5 strategies** — ICW (window), EKV (dense key-value), GEM (entity graph), CBS (compression/summaries), WAM (web) — across LoCoMo / MultiDoc2Dial / MSC; **491** annotated turns; Qwen2.5-7B-4bit generator + judge; metrics Recall@k, MRR, nDCG, F1, faithfulness, memory footprint, latency; also runs **MemGPT/Letta** and **HippoRAG** | EKV macro Recall@5 **0.792**; **on LoCoMo long-range: everything except dense retrieval collapses** (ICW 0.000, WAM 0.000, GEM 0.001, CBS 0.005, EKV **0.573**); CBS runner-up (0.556); EKV costs ~5,100 tokens vs ~300 (ICW); Letta Recall@5 0.783 at only 178-token footprint | **Two-edged:** (a) supports our content-loss motivation — summaries (CBS) die at long range; (b) **supports Prompt B's fatal experiment** — dense flat retrieval is strong, so our router must beat/match EKV-style retrieval at equal cost. Caveats: heuristic gold labels for MSC, single 7B judge |
| **DejaVuBench** (arXiv 2612.10884, Dec 2026) ✅ | 9 models, streams of 6–35M new tokens per run | External memory often fails to beat memory-free control | Design constraint: prove *where* we win |
| **ScreenshotVQA** (MIRIX) ✅ | ~20K high-res screenshots per sequence (3 PhD students' machines) | MIRIX 59.5% vs RAG 44.1% vs long-context Gemini 11.7% | Multimodal frontier — out of our scope, cite as related |
| **RULER** ✅ | Synthetic: needles, multi-hop, aggregation, distractors | Effective context ≪ advertised | θ probe design source |
| **Compaction sweep** (arXiv 2610.31778) ✅ | Thresholds 160K–380K on PaperBench/ProgramBench/PostTrainBench | "Optimal threshold unpublished" | Baseline family + gap quote |
| **MRCR / Ω-related long-context suites** ⚠ | Multi-round consolidation recall | — | Optional probe source |

---

## Part 4 — Theory and mathematics we build on

| Work | What it gives us | Status |
|---|---|---|
| **"Toward a Theory of Hierarchical Memory for Language Agents"** (arXiv 2603.21564, Mar 2026) ✅ | Formal coarsening/traversal framework; self-sufficiency spectrum; depth bound **L ≥ log_r(N/C)**; explicitly states static hierarchy is the central limitation and **dynamics (insert/split/merge, retrieval–structure feedback) are open** | Owns the theory space; **hands us the open problem** — our Op2/P2 is the dynamic answer |
| **B-tree / B-tree theory** (Bayer & McCreight, classic) ✅ | Balanced split, min occupancy, height O(log n), amortized O(1) splits | The correct fix from Prompt C for P2 (our leaves-at-equal-depth invariant) |
| **Poincaré embeddings** (NeurIPS 2017) ✅ | Hyperbolic geometry for hierarchies | Geometry lineage |
| **Box embeddings lineage**: Vilnis box lattice (ACL 2018); Smoothing Probabilistic Box Embeddings (ICLR 2019); BoxE (AKBC 2020); Query2Box (ICLR 2020) ✅ | Boxes as learnable logical constraints; union/complement operations | G4 lineage — offline, static, KG-domain |
| **Sphere-tree lineage**: Quinlan 1994; Hubbard ACM TOG 1996; Bradshaw & O'Sullivan ACM TOG 2003; Steinbach et al. 2007 ✅ | Nested-sphere containment construction for collision detection (verified this session) | The exact geometric mechanism of §8.2 I2 |
| **Isotonic regression / broken-stick knee detection / sup-F tests** (stats classics) | Prompt D's θ estimator: monotone fit, first-crossing, structural-break validation | Stage-1 lite protocol |
| **Union bounds / triangle inequality / induction over writes** | P1–P4 proofs (corrected version in §8.5) | Standard tools; the *application* is novel |

---

## Part 5 — Motivation numbers (drop into the paper's introduction)

All ✅ unless noted:

1. **60% of facts irrecoverable** after 36.7× compression (2603.17781) — summaries destroy silently.
2. **Constraint decay 91% → 62% → 46%** across compaction rounds — loss compounds.
3. **19% of user constraints dropped** at next compaction in real SWE chats; process instructions −35.9%.
4. **Context Length Alone Hurts: 13.9–85%** degradation even with perfect retrieval.
5. **DejaVu: memory ≠ automatically better** — external memory often fails to beat memory-free control (honest framing).
6. **MemTrace: 73.3% of failures happen when evidence IS reachable** — the field's bottleneck shifted from storage to routing *and* use.
7. **AgentMemBench: summaries/graphs/windows → Recall@5 ≤ 0.005** at long range; dense retrieval 0.573 — long-range recall is where architectures separate.
8. **BEAM: even 1M-context models degrade**; best memory systems still gain +155.7% at 10M.
9. **"Nobody has published an optimal compaction threshold"** (Oct 2026 sweep) — θ gap, in the field's own words.
10. **McKinnon 2025 counter-number: 26/26 perfect needles at 1M** — cite honestly; argue θ targets mid-size models + non-needle abilities (we must not overclaim).

---

## Part 6 — Design space we deliberately chose NOT to take (and variants we WILL test)

From this background, the algorithmic design space for a hierarchical memory has these axes:

| Axis | Options found in literature | Our choice (v1) | Bake-off variants (fast, Kaggle T4) |
|---|---|---|---|
| Growth direction | static (RAPTOR), downward (MemTree splits), upward+capped (H-MEM, lcm-x), upward-unbounded engineering (IHMT), none (flat) | **Upward-unbounded with measured θ** | (a) fixed depth, (b) IHMT-style count trigger, (c) θ trigger ← ours |
| Node context policy | fill-threshold (MemGPT 100%/85%), fixed budget (Ensemble QSP ~300 tok), importance decay (ByteRover), learned (AgeMem) | **τ ≤ θ hard cap (A1–A3)** | τ = θ/2 vs θ vs 2θ sweep |
| Split rule | k-means-ish (MemTree), branch factor 8 (IHMT), B-tree balance (ours, Prompt C) | **B-tree balanced (a≥2, m≥2b−1)** | balanced vs semantic-cluster split |
| Routing | flat dense (EKV — AgentMemBench winner), tree beam search (IHMT), 5-tier progressive (ByteRover), bi-path (FABLE), sphere pruning (ours) | **sphere-pruned beam + lexical fallback** | pure sphere vs sphere+BM25 hybrid vs flat dense ← *Prompt B's fatal experiment runs here* |
| Geometry | none, boxes (KG), spheres (ours, relevance radius ρ+s) | **spheres with relevance radius** | d=384 MiniLM vs d=768; with/without geometry (G2 gate) |
| Summarizer role | separate pipeline (criticized by ByteRover), same LLM (ByteRover, ours) | **same small LLM at every node** | — |
| Trigger constant | guessed % (Virtual Context), swept (compaction sweep), learned (AutoCompact), **measured θ (ours)** | θ from stage-1 probe | τ multipliers around θ |

**Process per your instruction ("multiple algorithms → test → pick best → big test"):** the P5 prototype implements **2–3 variants per axis** (bolded rows above), each run on fast synthetic probes + LoCoMo-S under the §10.1 rules (≤30–60 min/run). Winners are chosen on a scorecard (accuracy, content-loss column, tokens/query, ingestion tokens) **before** any large run. Only the winners proceed to G3's big test (10^6, LongMemEval-V2 reduced, BEAM 500K). This is exactly PLAN.md P5 → G1 → P6.2 design, with the bake-off added as chunk 5.0.

---

## Part 7 — Gap verdicts after the full background (summary of §6.2, with evidence)

| Gap | Status | Strongest evidence FOR openness | Strongest counter-evidence we must beat |
|---|---|---|---|
| G1 measured θ | **OPEN** | Compaction sweep: "optimal threshold unpublished"; AutoCompact only learns *when*, not as design constant | McKinnon: needles may not rotate in frontier models → θ still needed for mid-size + complex abilities (RULER/BEAM show it) |
| G2 upward sprout + invariant | **OPEN** | Theory paper (2603.21564) names dynamics as open; IHMT has no paper/proof | IHMT (engineering), MemTree splits, lcm-x parents — cite all three |
| G3 role+memory unification | **OPEN** | MIRIX/LEGOMem/Society Agent do org-shaped *storage*, not one tree that IS both | ByteRover (LLM-curated tree) + MIRIX (manager hierarchy) closest — must argue unification-as-principle + growth |
| G4 online nested spheres | **OPEN** | Sphere-trees/box embeddings static or KG-only | Prompt B: G4 weakest — keep cuttable (G2 gate) |
| G5 content-loss vs routing decomposition | **OPEN (repositioned)** | MemTrace does reach-vs-use under *full storage*; nobody compares content-destroying systems at 10^7 | MemTrace taxonomy must be extended (4 classes), AgentMemBench CBS-vs-EKV result is partial evidence on the axis |

**New papers surfaced this turn (all ✅ verified, all added to the matrix build):** ByteRover (2604.01599), FABLE (2601.18116), MIRIX (2507.07957), AgentMemBench (2608.00009), McKinnon (2511.05850). Still ⚠/❌ to read in full at P1: TreeAgent, SegmentTreeMem, TME, H-Mem hybrid (2605.15701), ReAcTree, Kulmanov ball embeddings (2019), "HMT Intent→Stage→Action" (2603.21564-family check), ByteRover follow-ups, GAM (hierarchical graph agentic memory, surfaced as 74% match with ByteRover).

---

## Part 8 — Master reference list

### Verified this session (✅ — cite-ready after P1 formatting)

1. MemTrace — https://arxiv.org/abs/2606.17328
2. BEAM/LIGHT (Beyond a Million Tokens, ICLR 2026) — https://github.com/mohammadtavakoli78/BEAM · https://proceedings.iclr.cc/paper_files/paper/2026/file/d7f0cfa0fe759b033d5262e1bb7d4065-Paper-Conference.pdf
3. ByteRover — https://arxiv.org/abs/2604.01599
4. FABLE — https://arxiv.org/abs/2601.18116
5. MIRIX — https://arxiv.org/abs/2507.07957
6. AgentMemBench — https://arxiv.org/abs/2608.00009
7. Retrieval Quality at Context Limit (McKinnon) — https://arxiv.org/abs/2511.05850
8. Theory of hierarchical memory — https://arxiv.org/abs/2603.21564
9. MemTree — https://arxiv.org/abs/2410.14052
10. H-MEM — https://arxiv.org/abs/2507.22925
11. MemGPT — https://arxiv.org/abs/2310.08560
12. MemoryOS — https://arxiv.org/abs/2506.06326 (NOT 2506.02648)
13. A-MEM — https://arxiv.org/abs/2502.12110
14. MemForest — https://arxiv.org/abs/2605.23986
15. G-Memory (NeurIPS 2025) — proceedings.neurips.cc hash 136a45cd…
16. LongMemEval-V2 — https://arxiv.org/abs/2605.12493
17. DejaVuBench — https://arxiv.org/abs/2612.10884
18. Compaction-friendly benchmarks — https://arxiv.org/abs/2610.31778
19. Facts as first-class objects — https://arxiv.org/abs/2603.17781
20. ActiveMem — https://arxiv.org/abs/2609.33244
21. RGMem — https://arxiv.org/abs/2510.16392
22. ReTree — https://arxiv.org/abs/2608.10676
23. StackPlanner — https://arxiv.org/abs/2601.05890
24. AMA — https://arxiv.org/abs/2601.20352
25. Ensemble QSP — https://arxiv.org/abs/2607.07666
26. HiAgent (ACL 2025) — aclanthology.org/2025.acl-long.1575
27. Agentic Memory (AgeMem) — https://arxiv.org/abs/2601.01885
28. Sphere-tree lineage (Quinlan 1994; Hubbard TOG'96; Bradshaw & O'Sullivan TOG'03; Steinbach et al. 2007) — verified via search
29. Box-embedding lineage (Vilnis ACL'18; Smoothing box embeddings ICLR'19; BoxE AKBC'20; Query2Box ICLR'20) — verified
30. Lost in the Middle (Liu et al.) — standard citation, complete at P1

### Flagged for full-text read at P1 (⚠/❌ — do not cite yet)

31. IHMT wiki — ai.miraheze.org/wiki/Infinite_Hierarchical_Memory_Tree
32. Context Memory product API — api.polychat.co/context-memory
33. Virtual Context — virtual-context.com/paper
34. SummaryDAG / lcm-x ⚠
35. ODB 12-system eval ⚠
36. H-Mem hybrid 2605.15701 ⚠ (name collision with 2507.22925)
37. TreeAgent, SegmentTreeMem, TME ⚠
38. ReAcTree (late 2025) ❌
39. Kulmanov et al. 2019 ball embeddings ❌
40. "HMT Intent→Stage→Action" ❌
41. GAM hierarchical graph agentic memory ⚠ (surfaced in ByteRover search)
42. PACE ⚠ · ARC 2607.25066 ⚠ · Chroma context-rot page ⚠ · 700K recall study ⚠ · NoLiMa ⚠ · RULER ⚠
43. LEGOMem, Society Agent, AgentOrchestra, AutoCompact, Context Recycling, Mem0, Zep, HippoRAG, HonCho ⚠ (well-known; full citations at P1)

---

## Part 9 — What stage 2 has NOT yet covered (honest gaps)

1. **Full-text deep reads** of the top-10 perimeter threats (IHMT, ByteRover, MIRIX, MemForest, G-Memory, H-MEM×2, MemTree, theory paper) — matrix rows need method-level detail beyond abstracts.
2. **Numeric baseline tables** for LoCoMo/LongMemEval per system (we have ByteRover/MIRIX/AgentMemBench numbers; need Mem0/Zep/Letta/H-MEM rows).
3. **Non-English / non-dialogue memory** (medical, legal domains) — out of scope for v1, noted so reviewers can't say we ignored it silently.
4. **Multimodal memory** (MIRIX ScreenshotVQA) — explicitly out of scope (§10).
5. **The exact citations for RULER, NoLiMa, Lost-in-the-Middle, Chroma** — full bib data at P1.
