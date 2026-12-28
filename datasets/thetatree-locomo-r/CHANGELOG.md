# Changelog

## v1.0 — 2026-12-28 (first public release)

Scope: all 10 LoCoMo conversations (`snap-research/locomo`, `data/locomo10.json`), 5,882 messages, 1,986 questions.

### Added
- Per-message labels for score A (evidence-based future usefulness) and score B (overview-ness, rubric R1).
- `messages.csv` and `probes.csv`, generated and checked by `scripts/build_locomo_r_dataset.py`.
- `split.csv` (train / dev / test), status PROPOSED.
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
- Split is proposed, not approved.
