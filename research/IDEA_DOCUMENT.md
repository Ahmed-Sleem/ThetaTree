# ThetaTree Phase 2 — Idea Document (working design draft)

> Source: `theta tree 2.pdf` — *"ThetaTree Phase 2: One Origin, One Space, Many Views — Unified polar memory for LLM agents (θ = topic, r = abstraction)"* (design draft built from brainstorming; self-contained).
> Role in repo: the project idea this research builds on. Companion to `BACKGROUND_RESEARCH.md` and `SOURCE_PAPER_NOTES.md`.

## 0. Summary
An LLM agent's context fills up and it forgets *why* it is doing what it is doing. Fix: **one memory space, one origin.** Every memory item is a point with an angle θ (its topic = direction of its text embedding on the unit sphere) and a radius r (its abstraction: small r = raw detail, large r = overview/rule/purpose). No fixed agents or levels; at each turn the model gets a *view* built for the current task — sharp (raw detail) near the task angle, blurry (overview only) far from it, and the biggest-r points (purpose, design language, key decisions) visible at every angle. **A role is just a view.** Worker = narrow sharp view; leader = wide blurry view. One model plays every role; geometry decides what each sees.

This generalizes Phase 1 (the "tower of nested spheres"): Phase 1 had agents 1,2,3 as balls of radius 1,2,3 with a cascade. Phase 2 makes radius **continuous**, removes fixed levels, and builds the window directly from geometry. Summarization/compaction are commodity parts (standard methods); the contribution is the **structure**: the unified (θ, r) space, how points get radii, how views are built, and the proofs/failure analysis.

## 1. Core principle
- **One origin.** Every item is a point `(θ, r)`. A role is a view. One model plays every role; geometry decides what each role sees.
- `θ = topic` (direction); `r = abstraction` (distance from origin). Detail near origin; overview/rules far out. (Convention fixed in §3.3: inner = detail, outer = overview.)
- Window for a turn = points passing the view rule for `(θ_task, sharpness)` within a token budget.
- **Raw records never deleted**: append-only archive with provenance IDs.
- **Organic principle (kept)**: the model never sees the geometry. It sees ordinary text, ordered overview-first, details-next, recent-last.

## 2. The space
- **Point**: `x = r · u`, where `u` = text embedding (e.g. MiniLM), L2-normalized; no training of the embedder. Windows of 3–5 messages used for chat (short messages are noisy).
- **Angular distance**: `d = arccos(⟨u_p, u_q⟩) / π ∈ [0,1]`; cosine computed **after centering** (§3.5).
- **Radius convention**: normalized `r̂ = r / r_max`; when a new outer band appears, `r_max` increases and `r̂` recomputed (Phase-2 form of "sprout a new root").
- **Unification with Phase 1**: quantize r to L integers + view "everything at/above my band" → recover the tower. Worker = tiny angular width + all radii; Leader = wide width + outer radii only. Cascade = optional baseline T0.

## 3. View (what the model sees at a turn)
Parameters: `θ_q` (task angle, 1 or 2–3 angles), `σ` (sharpness), `budget` (split: anchor ~10–15%, view ~55–65%, recent ~20%, ticket 1-line, task).
- **Layout (outside-in, like the old cascade order)**: `[ANCHORS] [VIEW] [RECENT] [TICKET] [TASK]`. Overview first, details near the new message.
- **Builder B-F (formula)**: eligible if `r̂_p ≥ f(d_p)`, `f` increasing with distance (near = everything, far = only high r). Shapes: F1 linear, F2 exponential, F3 fovea/parafovea/periphery bands. Anchors = any `r̂ ≥ r_anchor` eligible at every distance.
- **Builder B-M (model asks)**: show TASK + INDEX (anchors + TOC per angular cluster) → model writes NEEDS → code fetches near each need with `r ≥ r_min`.
- **Builder B-X (mix)**: B-F base (~70%) + one model correction round (~30%).
- **Task angle source A1–A4**: task message embed / moving average of last k / model-written phrase / multiple angles (min over centers).
- **Rebuild policy W1–W3**: every turn (clean, costly) / at task boundaries / hysteresis on angle shift (cache cost).

## 4. Radius: who gives a point its radius? (Decision: test all)
- **R1 Count**: `r = log(1+count)`. Measured, no model. Weakness: a rule stated once has r=0 → disappears far from its angle.
- **R2 Model rating**: LLM rates abstraction 0–4. Handles lone-rule case; costs a call (batched), noisy.
- **R3 Promotion count**: r grows by 1 per promotion. Same lone-rule weakness.
- **R4 Trained radius model**: small regressor `r = g(text, u, features)` on frozen MiniLM + cheap features. Cheap at inference.
- **R5 Hybrid**: `max(R1, R4/R2)`. Summaries from count, raw rules from scope.
- **R6 Two-axis**: store `r_count` (compression) and `r_scope` (globality); view uses either or sum. Diagnostic.
- **Trained model training data**: (1) synthetic compression ladder labeled by log(count)/level; (2) LLM-judged scope labels 0–4 (item 2 essential — otherwise it learns "summary style" not importance); (3) hard cases (planted rules, jokes, corrections). Loss MSE/ordinal; calibrate to [0,1]. Eval: Spearman vs LLM scope, rule recall, noise leakage, downstream rule adherence.

## 5. Window build & dedup
- At summary time: `count = Σ children counts`; `r = max(r_children)+δ` or R1/R2/R4 on summary text; children pointers stored, children not deleted.
- **Dedup (D0–D4)**: hide a summary when its details are already shown; `γ = 1.0 / 0.5 / >0`, plus reverse mode (show summary → drop low-priority children). Subtle: a summary of 50 with 3 shown loses the gist of 47 — test the thresholds.
- `superseded_by` points excluded from every view.

## 6. Promotion algorithms (raise radius / create higher-r version)
All candidates; any combination. **V0–V8** pipelines to compare (no-selection → Tags → Recurrence → Coverage → Centrality → Tags+Recurrence → full pipeline → +Centrality → +R4).
- **Recurrence**: a direction returning across tasks = a rule (not detail). Cost: one matmul. Misses lone rules.
- **Coverage**: farthest-point sampling spreads points over directions (protects small topics). Loves outliers.
- **Gap-filling**: promote only points far from what the outer band already holds. Needs Supersession first (a contradiction is "near").
- **Centrality**: closest to a region's mean direction (the headline "what is this about"). Misses rare rules.
- **Supersession**: a new point near an old promoted one on the same ray replaces it (Stripe→PayPal). Needs confirm (yes/no call or cue words).
- **Tags (not geometry)**: agent marks DECIDED/RULE/DONE; always candidates, high radius. Model-dependent (accepted, organic).
- Open: how selected points relate to the written summary — (a) algo picks, model writes from those; (b) model writes freely, algo adds missed; (c) algo decides alone (mechanical list). Test all three.

## 7. Growth (store grows, window never does)
- **Episode summaries** at task end (raw → one/few r1 summary points, pointers, tagged lines verbatim).
- **Regional compaction**: when a (region, band) exceeds `cap_k`, group points in time order within region, summarize to next band.
- **Outer overflow = new "root"**: anchor set must fit its budget (~10–15%); on overflow, summarize into new highest-r band; repeated overflow → unbounded capacity.

## 8. Invariants to prove
1. Bounded window (≤ budget by construction). 2. Bounded anchors. 3. Unbounded capacity (disk grows, window doesn't). 4. Height O(log n) ≈ log_ρ(N/W). 5. Lossless archive (content loss = 0 by construction; failures are radius/angle/assembly/use only). 6. Pointer integrity (every non-raw point traces to raw).

## 9. Evaluation plan
- **Axes (everything tested)**: radius rule R1–R6; builder B-F/B-M/B-X (F1/F2/F3); dedup D0–D4; angle A1–A4; rebuild W1–W3; Fix A (keep direction) vs Fix B (re-embed+pointer); promotion V0–V8; anchor share 5/10/15/20%; fill 70/85/95%; hygiene on/off; geometry centering/whitening on/off. Method: screen one axis at a time (fast, small), keep top 1–2, then combine winners at larger scale. Compute 2× Kaggle T4; ≤30–60 min/test; small local models (Qwen2.5 0.5B–3B, MiniLM).
- **Main test**: plant ~5 rules early, ~5 jokes, a decision change at turn ~200 (Stripe→PayPal); run 300–1000 turns forcing compactions + new outer bands; measure rule adherence/survival, noise leakage, supersession accuracy, first-10-turns quality after an outer-band growth event.
- **Standard benchmarks (secondary)**: LongMemEval, LoCoMo, BEAM.
- **Baselines (same token budget)**: (1) plain context + compaction; (2) one combined summary window; (3) flat dense RAG over raw (the "fatal experiment"); (4) RAPTOR-style collapsed tree; (5) MemGPT/Letta paging; (6) T0 = Phase-1 tower; (7) Phase-2 with radius ignored (angle-only retrieval — proves the radius axis matters).
- **Failure decomposition (claimed contribution)**: for us + every baseline, report which stage lost the fact — Content loss (zero for us) / Radius error / Angle-routing error / Assembly error / Use failure.

## 10. Claims & gaps
- **Claims**: (1) role–memory unification (role = view over one space, one model); (2) unified polar memory (θ=topic, r=abstraction, view rule sharp-near/blurry-far/anchors-everywhere); (3) radius assignment (measured/model/trained, compared); (4) promotion algorithms + failure-mode analysis + pointer-linked radial promotion; (5) upward unbounded growth with proven invariant; (6) failure decomposition across systems.
- **Not claimed**: summarizer, compaction method, the 85% threshold.
- **Cuttable**: geometry details (claims 2–4); paper should survive on claims 1, 5, 6 + Phase-1 tower if geometry doesn't beat non-geometric baselines.
- **Top gaps/risks**: looks like RAG ("RAPTOR plus search") → must beat baselines 3,4,7 and articulate what's ours; count-radius hides lone rules; cache-breaking from per-turn windows; wrong angle = wrong details; trained radius learns summary style not importance; dedup can lose info; direction drift (Fix A vs B); narrow cone/noisy short messages (centering/windowing/ranks); "geometry is only a drawing" → must show ≥1 job where (θ,r) wins.

## 11. Key open decisions (for the user)
1. Does Phase 2 replace the tower, or is the tower the baseline/special case? (assumed: special case)
2. Which radius rule(s) survive fast screening?
3. Which builder + `f` shape?
4. Dedup `γ`, and whether summary or details win.
5. Rebuild policy given cache cost.
6. Labels/size for the trained radius model.
7. The exact experiment showing the radius axis beats angle-only and RAPTOR-style retrieval at equal tokens.
