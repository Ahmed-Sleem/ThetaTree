# ThetaTree

Conversation-relative radius memory for agents. Each message gets a direction
(its embedding) and a **radius** in [0, 1]: how overview-like or useful it is,
measured against its own conversation. Retrieval scores a message as
`cosine(query, message) + lam * radius` and fills a fixed word budget greedily.

- The radius of a message uses only earlier messages (causal). It is computed
  when the message is written and never changed afterwards.
- Messages with fewer than `M0 = 10` earlier messages get a neutral radius of 0.5.
- No dataset labels are used at inference time.

## Install

```bash
pip install -e .            # core package, no dependencies
pip install -e ".[test]"    # plus pytest
```

## Use

```python
from thetatree import ThetaTreeMemory

mem = ThetaTreeMemory(m0=10)
mem.add("m1", session=1, text="We moved to Tanta in March.", raw=0.4, vector=[0.1, 0.9])
ids = mem.retrieve(query_vector=[0.0, 1.0], budget_words=200, lam=0.5)
```

`raw` is the message's raw usefulness score (from the learned model in the
experiments). `vector` is the message embedding. The package does not embed text itself.

## Run the tests

```bash
python -m pytest -q tests
```

The tests call the package; they do not re-implement it. The v4 scorer runs on Kaggle GPU
via `.github/workflows/kaggle-dyn-v4.yml` (see `kaggle/dyn_v4/`).

## Status

Early research code (v0.1.0). The current work is the v4 dynamic scorer: `research/VISION_V4_SPEC.md` and
`research/DECISIONS.md` (latest decisions D60 to D63).

## Citation

Placeholder, to be completed on publication:

```
@misc{thetatree2026,
  title  = {ThetaTree: conversation-relative radius memory for agents},
  author = {Sleem, Ahmed and others},
  year   = {2026},
  note   = {Code: https://github.com/Ahmed-Sleem/ThetaTree}
}
```

## Licence and credits

Code: MIT (see `LICENSE`). Reused material and data licences: see `ATTRIBUTIONS.md`.
The LoCoMo dataset is not stored in this repository and carries its own licence.
