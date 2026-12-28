# Changelog

## Unreleased — batch re-score

### Changed
- **Batch-size deviations re-scored.** conv-41 batch 16 (63 messages, rows 600–662), conv-47 batch 17 (49 messages, rows 640–688) and conv-48 batch 18 (1 message, row 680) were re-scored under the normal per-batch procedure. 113 score-B rows were replaced. Original and new rows are in `process/rescore/`.
- Re-score agreement with the original B levels: 80/113 exact (70.8%), mean absolute difference 0.398 levels, 33 rows changed. Raw data in `process/rescore/agreement.json`.
- `messages.csv` regenerated from the labels files; `--check` passes.

- `split.csv` status changed from PROPOSED to APPROVED (user approved 6/2/2: test conv-41, conv-47; dev conv-30, conv-44; train the rest).
- Licence check: upstream `LICENSE.txt` is CC BY-NC 4.0; the card uses it.

- Second-pass check of score B on 30 train messages: 24/30 exact agreement (mean abs diff 0.367). Same-agent self-check, not an independent labeller. No labels changed. Details: `process/second_labeller/README.md`.

### Documented
- Category mapping for the `category` field (1 multi-hop, 2 temporal, 3 open-domain, 4 single-hop, 5 adversarial), from the LoCoMo evaluation code.

## v1.0 — 2026-12-28 (first public release)

Scope: all 10 LoCoMo conversations (`snap-research/locomo`, `data/locomo10.json`), 5,882 messages, 1,986 questions.

### Added
- Per-message labels for score A (evidence-based future usefulness) and score B (overview-ness, rubric R1).
- `messages.csv` and `probes.csv`, generated and checked by `scripts/build_locomo_r_dataset.py`.
- `split.csv` (train / dev / test), status PROPOSED at the time of v1.0 (now APPROVED, see Unreleased).
- Licence and attribution notice (CC BY-NC 4.0, inherited from LoCoMo).

### Corrections made during the build
- **conv-50 `D4:5` double count.** The scoring worksheet counted `D4:5` twice in question 6. Under R1-E each id counts once per question. Corrected: `A_raw` 2,020 → 1,515; `A_norm` 0.7495 → 0.5622. Conv-50 references: 268.
- **Evidence totals.** The expected total moved from 2,819 to 2,821 (after the D30:05 repair) and then to **2,820**, once the double count was removed.
- **Public calibration key removed.** The R1 calibration answer key had been merged into `main` in an earlier PR. It has been removed, since a public key makes any future blind calibration impossible.
- **Repository layout.** Labels, worksheets, reports, and calibration items moved into `datasets/thetatree-locomo-r/`. The raw LoCoMo file is not redistributed.

### Decisions recorded in this version
- **D30:05 repaired to D30:5** (kept). Dropping it would leave question 70 ("When did Dave buy a vintage camera?") with no evidence. Recorded in `research/DECISIONS.md`.
- **Calibration gate R2 waived** (21/30 agreement, limit 4). Recorded in `research/DECISIONS.md` D9. This is a known limit.

### Known issues carried into v1.0
- Batch-size deviations (conv-41 63-message batch, conv-47 49-message batch, conv-48 1-message batch with no reread note).
- Score B is skewed (67% level 1).
- Score A favours older messages by construction.
- Split was proposed at v1.0; approved by the user later (6/2/2, see Unreleased).
- Batch-size deviations: resolved by the re-score (see Unreleased).
- Licence discrepancy (arXiv says CC BY-NC-SA 4.0; upstream LICENSE.txt says CC BY-NC 4.0) still needs confirmation before public release.
