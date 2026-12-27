# Source Paper — Key Notes (our recent paper)

> Source: `stable_sphere.pdf` → **"Pricing the temperature: Choosing a contrastive temperature from a stated exchange rate between seed stability and accuracy"** — Ahmed Sleem, Nihal Ahmed Adly, Mohamed S. Amer, Ahmed B. Zaky.
> Repo: `github.com/Ahmed-Sleem/stable-sphere-embeddings` (2026). All numbers reproducible from the repo.
> Status: extracted to this file; **original PDF deleted** after extraction (per request).

## 1. One-sentence core
The contrastive temperature `T` is an **exchange rate** between *seed stability* (run-to-run geometric agreement) and *accuracy* — not a switch — and it can be priced before training and turned into a cheap selector.

## 2. Problem it solves
- Train the same encoder recipe twice, change only the seed → nearly same accuracy, but the **embedding geometry** (all pairwise distances) can differ by ~⅓ of its own scale (measured freedom 0.25–0.45 of reference geometry across corpora).
- Replay of one seed reproduces geometry to 1.5e-6 → it is real seed dependence, not numerical noise (ratio R = S/W ~ 1e5).
- Today `T` is either *learned* (full training run, returns a number with no stated price) or *grid-searched* (6-point × 3 seeds = 18 runs before the real experiment).
- Question answered: given a **stated rate λ** (how much disagreement is worth per unit of accuracy), return a temperature as good as a full ladder using few runs.

## 3. Toolkit (two quantities + one protocol)
- **Disagreement `PIP`**: mean relative Frobenius distance between Gram matrices of unit-norm embeddings across runs (lower = better). Replay floor `W = 1.5e-6`; report `R = S/W` beside every spread.
- **Accuracy `q`**: class-neighbourhood purity (no training/probe/classifier needed); tracks retrieval; nDCG@10 / Recall@100 in repo, never contradict.
- **Matched-drift protocol (the key methodological point)**: temperature also changes *how far* fine-tuning moves the encoder; drift (mean cosine fine-tuned↔pretrained) is the strongest predictor of disagreement (r = +0.96 pooled). So bisect the LR until each arm lands on a **target drift**, then compare. Without this control "you can measure anything." Every number matched-drift unless stated.

## 4. Main findings
- **Soft T is a bargain**: −76.1% / −84.4% / −83.9% disagreement for +0.005 / +0.006 / +0.029 accuracy (agnews, emotion, 20ng). A 4th corpus (yelp) −85.9% for +0.001. No accuracy loss bought.
- **Sharp T is a smaller bargain**: +0.034 / +0.043 accuracy on corpora with headroom, for +13.9% / +23.5% more disagreement. On fine-grained labels (emotion) it does nothing.
- **No cliff**: accuracy falls *smoothly* with drift (family-dependent slope), so any point on the trade is defensible — which is what makes a rate parameter work.
- **Sign is not universal**: on bbc-news, softening *raises* accuracy by 0.14 (coarse labels reward group-level structure). So "soft costs a little accuracy" must never be quoted as fact; the selector is measured per corpus.
- **Anomaly at T ≈ 0.10**: accuracy collapses to 0.596 while disagreement is already low; reproduces across seeds and a fresh single-seed run. Unexplained; method is built to *survive* it (never extrapolates the accuracy curve), not explain it.

## 5. Pre-training price (the half we can predict)
- **Effective negatives `neff(T)`** = exp(entropy of softmax over batch similarities); computed from the **frozen encoder**, bounded by batch size. This is what `T` really buys/sells.
- **Hinge**: `neff(T)` flat = 1 below a threshold, then rises; closed-form from frozen similarity; never tuned. Below hinge, changing T changes nothing.
- **Power law**: `PIP ≈ c · neff(T)^−β`, β = 0.36 (agnews, R²=0.99) and 0.64 (20ng, R²=0.99). Reported as a **range 0.36–0.64**, not a constant (a 3rd corpus can't pin an exponent). Honest provenance: an earlier single-exponent (0.41) was retracted after an audit showed a column was never recorded.

## 6. Method (selector)
- User states `λ ≥ 0`. Normalize accuracy `q̂` and disagreement `p̂` to [0,1] over the band `B=[0.005, 2.0]`. Optimize `Hλ(T) = q̂(T) − λ p̂(T)`.
- Free term `p̂(T)` from frozen encoder (power law). Measured term `q̂(T)` located with 2 arms for local slope, then jumps.
- Loop: compute `neff` → fit β → measure both band ends (2 arms) → interpolate → measure the balancing T → re-score with the range over *all* arms seen, return best.
- **Parameters (not knobs)**: λ (user), β=0.4 (answer changes ≤1.02× over 0.20–0.55), h=0.7, trust=0.8, band=[0.005,2].
- **Results**: offline vs 9-row ladder → returns argmax at regret 0.000 in 5–7 arms (vs 18). Live on 20ng (held out): returns soft edge argmax at every rate, 15 runs vs 31. Synthetic: median regret 0.0000, 98% draws within 0.02, 5 arms.

## 7. Negative results (same standard of evidence)
At matched drift, 3 seeds, all fail: batch-order control (inside noise), Polyak averaging (drift artifact), EMA (dominated by init), **soft→sharp annealing** (a constant soft T dominates it: −76% for −0.012 vs schedule's −71.9% for −0.034), **adaptive controller** (mechanics right, target wrong → collapses to band floor because its `neff` target uses a corpus-varying exponent), `PIP ∝ 1/√neff` (falsified), `T ∝ batch-similarity spread` (not constant).

## 8. Relation to prior work (the Q1 lineage we sit in)
- Hardness-aware contrastive loss — Wang & Liu, **CVPR 2021** (gradient on negative ∝ exp(s/τ); useful range T≈0.07–0.2).
- CLIP learned temperature — Radford et al., **ICML 2021**; per-sample / adaptive variants (ICML 2023).
- Hyperparameter *transfer* (zero-shot) — Yang et al., **NeurIPS 2021** (our free half = that move on the stability side).
- Effective batch / noise scale — McCandlish et al., 2018 (why `neff` is the right control variable).
- Training variance / between-seed term — Jordan, **ICLR 2024** (our object is geometric variance, replay floor 1e5× smaller).
- Concurrent: temperature-free contrastive loss, arXiv 2501.17683 (cited, not support).

## 9. Why this seeds ThetaTree (the "build over my recent things" link)
1. **The repo is literally "stable-sphere embeddings."** ThetaTree's memory space is built on the *direction* of a text embedding on the unit sphere (θ = topic). This paper is the methodological foundation that makes that **directional geometry reproducible across seeds** — i.e., it tells you how to pick the contrastive temperature so the θ you route on is stable, not seed-lucky.
2. **Pre-training-free pricing is reusable.** The `neff`/power-law lens prices a design constant *before* any training. ThetaTree needs exactly that for its radius/threshold choices (the "measured θ" gap): a freeze-encoder proxy + a few measured arms beats a full sweep.
3. **The matched-drift / replay-floor discipline is our experiment template.** ThetaTree's failure decomposition (radius / angle / assembly / use) should adopt the same honesty bar: every spread reported with its replay floor, every number traced to a stored result, instrument errors kept in the audit.

## 10. Limits to carry forward
One live corpus; one parameter poor provenance; interior regime never exercised live (both optima were band edges); quality claims on 2 of 5 corpora; 3 seeds (no p-values); no cost-matched learnable-T baseline (paper's stated missing experiment); anomaly at T≈0.1 unexplained. → For ThetaTree, run the selector logic on ≥2 corpora and add the cost-matched baseline it admitted was missing.
