# Kaggle eval run: tests on Kaggle (workflow run 52663850162)

Kernel `a7medsleem/thetatree-eval` (CPU, internet on for the git clone), status COMPLETE.

Verified from the kernel log (`thetatree-eval.log`):
- git clone of `arena/2d59beb7-thetatree`: exit 0
- `thetatree 0.1.0` imported from the cloned repo
- pytest: exit 0, **19 passed in 1.79s**
- smoke: `causal_radius` length 12, first 0.5, last 0.822
- smoke: `retrieve` returned `['b', 'a']`

Notes:
- Earlier runs 52663552021 and 52663850162 were workflow fixes. Run 52663552021 completed the kernel but its report step failed. Run 52663850162 completed the kernel, but its report step dumped the cloned `.git` folder, so the report was replaced by this summary.
- Kaggle output sits in `out/`. The clone is inside the output folder; move it outside for a cleaner report in a later run.

RESULT: TESTS_PASSED (19/19 on Kaggle)
