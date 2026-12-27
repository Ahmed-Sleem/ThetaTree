# ThetaTree Phase 2 — Background Research (Q1 / Top-Tier Filtered)

**Purpose:** usable, cite-ready background research for the ThetaTree Phase 2 paper (unified polar memory: `θ = topic`, `r = abstraction`). Built from the prior Stage-2 compendium, re-filtered to **Q1 / top-tier venues only**, supplemented with a targeted 2026 literature pass for the geometry lineage, and linked to our own prior work.
**Companion files:** `IDEA_DOCUMENT.md` (the idea), `SOURCE_PAPER_NOTES.md` (our recent paper).
**Target venues:** TPAMI / Nature Machine Intelligence / ICLR / NeurIPS / ACL / CVPR (Q1, 20+ IF where applicable).
**Date:** 2026-12-23.

---

## Filter policy (read first)
- **Tier A — Q1 / top-tier published.** Cite-ready for a Q1 paper. Venue verified this pass unless noted.
- **Tier B — preprint, not yet Q1-indexed.** Essential for novelty/perimeter but unverified venue. Keep for the gap analysis; **verify venue (and that it is not retracted/superseded) at paper stage (P1) before citing as support.** Many 2025–2026 agent-memory papers live here.
- **Dropped from this Q1 version:** product/engineering APIs, wikis, vendor blogs, and all `⚠/❌` unverified items from the prior compendium. They remain discoverable in `workspace/attachments/BACKGROUND_RESEARCH.md` if needed.

---

## Part 0 — The field in one paragraph
Memory research for LLM agents (2024–2026) runs in five streams: (1) **paging/compaction** (MemGPT → Letta) managing finite context like an OS manages RAM; (2) **hierarchical/tree memories** (RAPTOR → MemTree → H-MEM → G-Memory) organizing recall in multi-level structures — mostly static or downward-growing; (3) **agent-curated structured stores** (A-MEM, ByteRover, MIRIX) where the LLM writes/links notes; (4) **benchmarks/diagnostics** (LoCoMo, LongMemEval, BEAM, MemTrace, AgentMemBench, DejaVuBench) showing long-horizon recall and *use* are where architectures separate; (5) **theory & geometry** (hierarchical-memory theory, B-trees, box/sphere embeddings, hyperspherical/angular embeddings). ThetaTree's novelty sits at the seam: **unified (θ, r) polar space + role-as-view + measured-θ trigger + content-loss-vs-routing decomposition** — none produced by any single stream. Its geometric substrate (unit-sphere direction `θ`, variable radius `r`) rests on a long, Q1-published **hyperspherical/angular-embedding lineage** that the prior compendium under-developed.

---

## Part 1 — The problem: context rot, compaction loss, memory that doesn't help

### 1.1 Context rot (the phenomenon θ measures) — Tier A where possible
| Work | Venue (tier) | What it did | Relation to us |
|---|---|---|---|
| **Lost in the Middle** (Liu et al.) | TMLR 2024 (peer-reviewed, mid-tier) | U-shaped position bias; middle-of-context recalled worst | Our F2 probe family; motivation for angle-based (not position-based) routing |
| **RULER** | 2024 (preprint → Tier B) | Synthetic long-context suite (needles, multi-hop, aggregation, distractors); effective context ≪ advertised | Diagnostic template for our θ probe families |
| **"Context Length Alone Hurts"** | 2025 (Tier B) | 13.9–85% degradation *even with perfect retrieval* | Motivates θ: bigger windows don't fix use, only access |
| **McKinnon, "Retrieval Quality at Context Limit"** | arXiv 2511.05850 (Tier B, Google) | 26/26 needles correct up to 0.92× of 1M on Gemini 2.5 Flash | Honest counter: simple single-fact retrieval may be solved in frontier models → our θ targets mid-size models + multi-hop/constraint/aggregation abilities |
| **NoLiMa** | 2025 (Tier B) | Memory eval without lexical overlap | Supports our adversarial/multi-hop benchmark choice |

### 1.2 Compaction/summarization destroys content (our content-loss axis) — Tier B (recent)
| Work | Venue (tier) | What it did | Relation to us |
|---|---|---|---|
| **"Facts as first-class objects"** | arXiv 2603.17781 (Tier B) | Compressed 2,000 facts 36.7×; re-tested recall → **40% recallable, 60% irrecoverable, 0% hallucinated** | Single most important number for our content-loss column: summaries lose *silently* |
| **Constraint-decay studies** | compactions (Tier B) | User constraints **91% → 62% → 46%** after 1/2/3 rounds | Loss compounds → argues for never-delete leaves |
| **SWE-chat constraint analysis** | Tier B | **19% of user constraints dropped** by next compaction; process instructions −35.9% | Real stakes: compaction breaks *instructions*, not just facts |
| **"Benchmarks Are Surprisingly Compaction-Friendly"** | arXiv 2610.31778 (Tier B, Oct 2026) | Swept thresholds 160K–380K; optimal threshold **unpublished** | Baseline family + gap quote: "nobody has published an optimal compaction threshold" → our measured θ fills exactly this |

### 1.3 Memory often doesn't help (the honest null) — Tier B
| Work | Venue (tier) | What it did | Relation to us |
|---|---|---|---|
| **DejaVuBench** | arXiv 2612.10884 (Tier B, Dec 2026) | 6–35M new tokens/run, 9 models → **external memory does NOT reliably beat memory-free control** | Our experiments must show *where* memory wins (retention, constraints, cost), not assume it; differentiated result = flat retention when baselines fail |
| **ODB: 12-system evaluation** | Tier B | Head-to-head of 12 systems; mixed, no universal winner | Baseline-selection input |

---

## Part 2 — Hierarchical & growing memory (our closest relatives)

### 2.1 Tree-memory lineage — Tier A anchors + Tier B perimeter
**Tier A (published, cite as foundation):**
| Work | Venue (tier) | What it did | Relation to us |
|---|---|---|---|
| **RAPTOR** | **ICLR 2024** (Tier A ✅) | Offline recursive embed/cluster/summarize → tree of summaries; query at all levels (tree traversal + collapsed tree) | The classic "tree of summaries"; closest prior art; baseline T4 (collapsed-tree retrieval). Our differentiators: continuous radius, view rule, role-as-view, measured θ |
| **G-Memory** | **NeurIPS 2025** (Tier A; per prior compendium, verify at P1) | Three-tier **graph** hierarchy for multi-agent; bidirectional traversal | Closest multi-agent hierarchical memory; keeps orchestration & memory separate → our unification claim survives |

**Tier B (preprints — verify venue at P1, but they define the perimeter and must be cited to differentiate):**
| Work | Venue (tier) | What it did | Relation to us |
|---|---|---|---|
| **MemTree** | arXiv 2410.14052 (Tier B) | Dynamic tree; O(log N) insert; leaf splits into parent+child; ancestors re-aggregate; theory via β well-separated | Closest *mechanism*; we add θ trigger, upward root growth, provenance leaves |
| **H-MEM** | arXiv 2507.22925 (Tier B) | Upward consolidation within fixed levels | Upward consolidation exists, depth fixed, trigger not measured |
| **IHMT** | wiki/Oct 2026 (Tier B, **no paper**) | Recursive file tree; 8 leaves→parent; upward forever; O(log n) | **Biggest engineering threat**: no paper, no measured trigger, no invariant proof, no geometry. Cite & differentiate hard |
| **MemForest** | arXiv 2605.23986 (Tier B) | Durable facts once; every view = derived result recomputed from children in time-ordered tree | Close to our leaf/summary split; differentiate via growth+θ+unification |
| **ByteRover** | arXiv 2604.01599 (Tier B, Apr 2026) | Agent-native **Context Tree** (Domain→Topic→Subtopic→Entry) + lifecycle (importance 0–100, decay, maturity) + 5-tier progressive retrieval; LoCoMo **96.1%**, LongMemEval-S **92.8%** | High-threat relative; **possible strong baseline**. Differentiators: no dynamic height, no θ, no invariant, no unification, no geometry |
| **MIRIX** | arXiv 2507.07957 (Tier B, UCSD/NYU) | 6 typed stores + Meta Memory Manager; ScreenshotVQA 59.5%, **LoCoMo 85.4%** | Closest to our leader/worker claim (manager hierarchy); flat topology, no depth growth, no θ |
| **ReTree / ActiveMem / RGMem / SummaryDAG / lcm-x** | Tier B (2025–2026) | Bounded-context / RL-learned tree actions / retrieval-grounded / DAG-of-summaries | Variants/cousins; read at P1 |

### 2.2 Paging / compaction / memory-OS lineage — Tier B (different layer)
| Work | Venue (tier) | What it did | Relation to us |
|---|---|---|---|
| **MemGPT → Letta** | arXiv 2310.08560 (Tier B, 2023) | OS-style virtual context; self-editing memory; paging at fill fraction | Archetype; flat 2-tier, threshold = fill, lossy page-outs. Our θ = principled replacement of their threshold |
| **MemoryOS** | arXiv 2506.06326 (Tier B) | OS-style segmented storage + rehearsal promotion | 2-tier paging descendant |
| **AutoCompact / Context Recycling / Virtual Context** | Tier B | Learned / threshold-by-filling compaction | "Trigger quality matters" motivation; our measured θ replaces fill-fraction triggers |
| **A-MEM** | arXiv 2502.12110 (Tier B) | Zettelkasten self-organizing flat network | Baseline |
| **Agentic Memory (AgeMem)** | arXiv 2601.01885 (Tier B) | LTM+STM learned as policy via RL | RL endpoint of design space; we are analytic endpoint |

### 2.3 Structured retrieval (routing-layer relatives) — mixed tiers
| Work | Venue (tier) | What it did | Relation to us |
|---|---|---|---|
| **FABLE** | arXiv 2601.18116 (Tier B, Qihoo360) | Forest-based adaptive bi-path retrieval; matches full-context quality with **31K vs 517K tokens (−94%)** | Routing cousin; offline indexing, RAG task, no agent memory/growth. Cite in routing motivation |
| **HippoRAG** | 2024/25 (Tier B) | Hippocampal-inspired KG retrieval (PageRank) | Graph-routing baseline |
| **Box embeddings (Query2Box / BoxE / Vilnis)** | **ICLR 2020 / AKBC 2020 / ACL 2018** (Tier A ✅) | Logical constraints as boxes; learnable union/complement | Our G4 geometry lineage — offline KG, never live agent memory |
| **Poincaré embeddings** | **NeurIPS 2017** (Tier A ✅) | Hyperbolic embeddings for hierarchies | Geometry lineage |
| **Sphere-trees (Quinlan 1994; Hubbard TOG 1996; Bradshaw & O'Sullivan TOG 2003; Steinbach 2007)** | classic (Tier A lineage ✅) | Nested-sphere containment for collision detection | The *containment construction* we adapt: parent sphere ⊇ child spheres |

---

## Part 3 — Geometry lineage (Q1-updated, the part the prior compendium under-developed)

This is the mathematical substrate of ThetaTree: a text embedding L2-normalized to the **unit sphere**, then addressed by **direction θ** (cosine/angle) and **radius r** (abstraction). The benefits of spherical/angular representation are a mature, Q1-published area — we should cite it as grounding, not reinvent it.

### 3.1 Why normalize to the sphere / use angle over raw coordinates — Tier A
| Work | Venue (tier) | Core finding | Project connection |
|---|---|---|---|
| **NormFace: L2 HyperSphere Embedding** | CVPR-adjacent / widely cited (verify exact venue at P1) | Forcing features onto a fixed-radius hypersphere makes the dot product a pure cosine; removes magnitude "cheating" | Justifies our L2-normalize-then-use-direction step |
| **SphereFace / CosFace / ArcFace** | **CVPR 2017 / 2018 / 2019** (Tier A ✅) | Angular margin losses separate classes by *angular distance*; tighter intra-class, wider inter-class | Angular margin = principled separation; our `f(d)` eligibility is a soft angular-margin rule |
| **Feature Collapse (Laurent & von Brecht)** | Tier A (verify) | Spherical projection stops the network using vector *length* as a proxy for frequency → rare & common items share one space | Directly supports dropping magnitude and re-encoding it as radius `r` |
| **HYPO / CIDER** | **ICLR 2023** (Tier A ✅) | Domain shift & OOD manifest as feature *scale*; hyperspherical embeddings isolate semantics (direction) from scale noise | Supports θ = semantic direction, r = separate scale/abstraction axis |
| **Spherization Layer** | **NeurIPS 2022** (Tier A ✅) | Represents *all* information using **only angles** (angular coordinates → Cartesian +1 dim, origin-passing hyperplanes); no info loss vs projection methods | Closest to our "depend on θ, not raw coordinates" principle; cite as the clean theoretical statement |
| **Deep Metric Learning with Spherical Embedding (SEC)** | **NeurIPS 2020** (Tier A ✅) | Angular distance disentangles norm & direction; adaptive norm constraint stabilizes direction updates | Supports angle-based similarity + stable routing |
| **VICReg** | **NeurIPS 2021** (Tier A ✅) | Variance/covariance regularization prevents collapse, enforces isotropic spread on the sphere | Relevant to the "narrow cone" hygiene problem (§3.5 of idea): uniformity matters |
| **CARE (rotationally equivariant contrastive)** | NeurIPS Workshop 2023 (Tier A-adjacent) | Augmentations → rotations on the spherical embedding | Optional: ties augmentation to angular geometry |

### 3.2 Our own prior work (foundation for the θ direction's trustworthiness)
- **"Pricing the temperature" (stable-sphere embeddings)** — Sleem, Adly, Amer, Zaky, 2026 (repo `github.com/Ahmed-Sleem/stable-sphere-embeddings`). See `SOURCE_PAPER_NOTES.md`. Establishes that the **embedding geometry is seed-stable only at the right contrastive temperature**, and that the stability side can be *priced before training* via effective-negatives power law. → ThetaTree's θ routing is only as good as the directional geometry's stability; our prior method is the principled way to set the embedder's temperature so θ is reproducible. This is the concrete "build over my recent things" link.

---

## Part 4 — Benchmarks & evaluation (our test floor)

| Benchmark | Venue (tier) | What it is | Role for us |
|---|---|---|---|
| **LoCoMo** | **ACL 2024** (Tier A ✅) | ~26K-tok multi-session dialogue; single/multi-hop, temporal, open-domain, adversarial | Primary accuracy benchmark; strong published baselines (ByteRover 96.1%, MIRIX 85.4%) |
| **LongMemEval** | **ICLR 2025** (Tier A ✅) | 500 Q, ~115K-tok histories; extraction, multi-session, temporal, knowledge-update, abstention | P5.1 gate — everyone reports it |
| **BEAM ("Beyond a Million Tokens")** | Claimed **ICLR 2026** but **unverified** → cite as **arXiv 2510.27246 (Tier B)** | 100 conv, 2,000 Q, up to 10M tokens; 10 memory abilities | Headline extreme-horizon table; free 128K/500K slices |
| **MemTrace** | arXiv 2606.17328 (Tier B) | Diagnostic; **73.3% of failures = evidence reachable but unsolved** (use failure) | Must cite in our decomposition; their "reach-vs-use" = our 4th class |
| **AgentMemBench** | arXiv 2608.00009 (Tier B) | 5 strategies (ICW/EKV/GEM/CBS/WAM) across LoCoMo/MultiDoc2Dial/MSC; **at long range summaries/graphs/windows → Recall@5 ≤ 0.005, dense retrieval 0.573** | Two-edged: supports content-loss motivation AND the "fatal experiment" (our router must beat/match EKV at equal cost) |
| **LongMemEval-V2** | arXiv 2605.12493 (Tier B) | 100–500 trajectories, 25M–115M token haystacks | G3 headline (reduced scale) |
| **DejaVuBench** | arXiv 2612.10884 (Tier B) | Memory often fails to beat memory-free control | Design constraint: prove *where* we win |
| **RULER** | 2024 (Tier B) | Synthetic multi-task long-context | θ probe design source |

---

## Part 5 — Theory & mathematics we build on
| Work | Venue (tier) | Gives us |
|---|---|---|
| **"Toward a Theory of Hierarchical Memory for Language Agents"** | arXiv 2603.21564 (Tier B, Mar 2026) | Formal coarsening/traversal; depth bound `L ≥ log_r(N/C)`; explicitly names *dynamics* (insert/split/merge, retrieval–structure feedback) as open → our Op2/P2 is the dynamic answer |
| **B-tree theory** (Bayer & McCreight) | classic (Tier A lineage) | Balanced split, height O(log n), amortized O(1) splits → our leaves-at-equal-depth invariant |
| **Poincaré / Box / Sphere-tree lineages** | NeurIPS'17 / ICLR'20-AKBC'20 / TOG'96–2007 (Tier A) | Geometry for hierarchies, logical constraints, nested-sphere containment |
| **Isotonic regression / broken-stick knee / sup-F tests** | stats classics | θ estimator (monotone fit, first-crossing, structural break) |
| **Union bounds / triangle inequality / induction over writes** | standard | P1–P4 invariant proofs (the *application* is novel) |

---

## Part 6 — Motivation numbers (drop into the Introduction)
All from Tier-B recent work above (verify primary at P1):
1. **60% of facts irrecoverable** after 36.7× compression (2603.17781) — silent loss.
2. **Constraint decay 91% → 62% → 46%** across compaction rounds.
3. **19% of user constraints dropped** at next compaction (SWE chats); process instructions −35.9%.
4. **Context Length Alone Hurts: 13.9–85%** degradation even with perfect retrieval.
5. **DejaVu: memory ≠ automatically better** — external memory often fails vs memory-free control.
6. **MemTrace: 73.3% of failures when evidence IS reachable** — bottleneck shifted from storage to routing *and* use.
7. **AgentMemBench: summaries/graphs/windows → Recall@5 ≤ 0.005** at long range; dense 0.573.
8. **BEAM: even 1M-context models degrade**; best systems still +155.7% at 10M.
9. **"Nobody has published an optimal compaction threshold"** (Oct 2026 sweep) — θ gap, in the field's words.
10. **McKinnon counter: 26/26 perfect needles at 1M** — cite honestly; argue θ targets mid-size models + non-needle abilities.

---

## Part 7 — Design space we chose NOT to take (and variants we WILL test)
| Axis | Options in literature | Our choice (v2) | Bake-off (fast, Kaggle T4) |
|---|---|---|---|
| Growth direction | static (RAPTOR), downward (MemTree), upward-capped (H-MEM/lcm-x), upward-unbounded (IHMT), none (flat) | **Upward-unbounded, continuous r, measured θ** | fixed depth / IHMT count-trigger / θ-trigger(ours) |
| Node context | fill-threshold (MemGPT), fixed budget (QSP ~300 tok), importance decay (ByteRover), learned (AgeMem) | **τ ≤ θ hard cap** | τ = θ/2 vs θ vs 2θ |
| Split rule | k-means (MemTree), branch-8 (IHMT), B-tree balance (ours) | **B-tree balanced** | balanced vs semantic-cluster |
| Routing | flat dense (EKV winner), tree beam (IHMT), 5-tier (ByteRover), bi-path (FABLE), sphere pruning (ours) | **sphere-pruned beam + lexical fallback** | pure sphere vs sphere+BM25 vs flat dense ← *fatal experiment* |
| Geometry | none, boxes (KG), spheres (ours, relevance radius) | **spheres, variable radius r** | d=384 vs 768; with/without geometry (G2 gate) |
| Summarizer role | separate pipeline vs same LLM | **same small LLM at every node** | — |
| Trigger constant | guessed % / swept / learned / **measured θ (ours)** | θ from stage-1 probe | τ multipliers around θ |

---

## Part 8 — Gap verdicts (Q1-framed)
| Gap | Status | Strongest evidence FOR openness | Strongest counter we must beat |
|---|---|---|---|
| G1 measured θ | OPEN | Compaction sweep: optimal threshold unpublished; AutoCompact learns *when*, not as constant | McKinnon: needles may not rotate in frontier models → θ targets mid-size + complex abilities |
| G2 upward sprout + invariant | OPEN | Theory paper names dynamics open; IHMT has no proof | IHMT, MemTree splits, lcm-x parents |
| G3 role+memory unification | OPEN | MIRIX/LEGOMem/Society Agent do org-shaped *storage*, not one tree that IS both | ByteRover + MIRIX closest — argue unification-as-principle + growth |
| G4 online nested spheres (variable r) | OPEN | Sphere-trees/box embeddings static or KG-only; **no Q1 paper does live variable-radius agent memory** | Keep cuttable (G2 gate) |
| G5 content-loss vs routing decomposition | OPEN (repositioned) | MemTrace reach-vs-use under *full storage*; nobody compares content-destroying systems at 10⁷ | MemTrace taxonomy must extend to 4 classes; AgentMemBench CBS-vs-EKV is partial evidence |

---

## Part 9 — Master reference list (tier-marked)

### Tier A — Q1 / top-tier published (cite-ready)
1. RAPTOR — Sarthi et al., **ICLR 2024**. https://arxiv.org/abs/2401.18059
2. LoCoMo — Maharana et al., **ACL 2024**. https://arxiv.org/abs/2402.17753
3. LongMemEval — Wu et al., **ICLR 2025**. https://arxiv.org/abs/2410.10813
4. G-Memory — **NeurIPS 2025** (verify exact title/authors at P1).
5. SphereFace — Liu et al., **CVPR 2017**.
6. CosFace — Wang et al., **CVPR 2018**.
7. ArcFace — Deng et al., **CVPR 2019**.
8. Poincaré embeddings — Nickel & Kiela, **NeurIPS 2017**.
9. Query2Box — Ren et al., **ICLR 2020**; BoxE — **AKBC 2020**; Vilnis box lattice — **ACL 2018**.
10. Spherization Layer — Kim & Kim, **NeurIPS 2022**. https://neurips.cc/virtual/2022/poster/53555
11. Deep Metric Learning with Spherical Embedding (SEC) — Zhang et al., **NeurIPS 2020**.
12. VICReg — Bardes et al., **NeurIPS 2021**.
13. HYPO / CIDER — **ICLR 2023** (hyperspherical OOD).
14. Hardness-aware contrastive loss — Wang & Liu, **CVPR 2021**.
15. CLIP — Radford et al., **ICML 2021**.
16. Hyperparameter transfer (zero-shot) — Yang et al., **NeurIPS 2021**.
17. Scaling exponents across parameterizations — Everett et al., **ICML 2024**.
18. Training variance / between-seed — Jordan, **ICLR 2024**.
19. Sphere-tree lineage — Quinlan 1994; Hubbard TOG 1996; Bradshaw & O'Sullivan TOG 2003; Steinbach 2007.
20. **Our prior:** "Pricing the temperature" (stable-sphere embeddings) — Sleem, Adly, Amer, Zaky, 2026. https://github.com/Ahmed-Sleem/stable-sphere-embeddings

### Tier B — preprint, verify venue at P1 (keep for novelty/perimeter)
21. MemTree (2410.14052) · 22. H-MEM (2507.22925) · 23. ByteRover (2604.01599) · 24. MIRIX (2507.07957) · 25. MemForest (2605.23986) · 26. AgentMemBench (2608.00009) · 27. McKinnon (2511.05850) · 28. Theory of hierarchical memory (2603.21564) · 29. MemTrace (2606.17328) · 30. DejaVuBench (2612.10884) · 31. Compaction-friendly benchmarks (2610.31778) · 32. Facts as first-class objects (2603.17781) · 33. LongMemEval-V2 (2605.12493) · 34. FABLE (2601.18116) · 35. A-MEM (2502.12110) · 36. AgeMem (2601.01885) · 37. MemoryOS (2506.06326) · 38. MemGPT (2310.08560) · 39. BEAM (2510.27246, claim ICLR'26 unverified) · 40. IHMT wiki (no paper) · 41. RULER (2024) · 42. Lost in the Middle (TMLR 2024) · 43. NoLiMa / Context-Length-Alone-Hurts (2025).

---

## Part 10 — What this Q1 pass has NOT yet covered (honest gaps)
1. **Venue verification of every Tier-B claim** before citing as support (esp. BEAM ICLR'26, G-Memory NeurIPS'25, NormFace exact venue).
2. **Full-text deep reads** of top perimeter threats (IHMT, ByteRover, MIRIX, MemForest, theory paper) — matrix rows need method-level detail beyond abstracts.
3. **Numeric baseline tables** per system on LoCoMo/LongMemEval (have ByteRover/MIRIX/AgentMemBench numbers; need Mem0/Zep/Letta/H-MEM rows).
4. **Non-English / non-dialogue / multimodal memory** — out of scope for v1, note so reviewers can't say ignored silently.
5. **Bridging sentence** from the hyperspherical-embedding lineage (§3) into the agent-memory contribution — draft in the paper's Related Work: "we borrow the Q1-established practice of angular/unit-sphere representation (SphereFace/CosFace/Spherization Layer/VICReg) and extend it from a *training-time* inductive bias to a *memory-time* structural primitive (variable radius r + view rule)."
