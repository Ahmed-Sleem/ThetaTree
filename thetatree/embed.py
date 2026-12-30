"""Embedders for the experiments (CONTRACT_V3 §5.2).

- minilm(): frozen sentence-transformers/all-MiniLM-L6-v2, unit-normalised.
  Needs Hugging Face access (the Kaggle notebook has it; the sandbox does not).
- hashing(dim): deterministic bag-of-words hashing vectors. For SMOKE TESTS ONLY
  (proves the pipeline runs offline). Its numbers are not results.

Both return a function: list[str] -> list[list[float]] (unit vectors).
"""
import hashlib
import math
import re

_TOKEN = re.compile(r"\w+")


def minilm(model_name="sentence-transformers/all-MiniLM-L6-v2", batch_size=64):
    from sentence_transformers import SentenceTransformer  # imported only when used
    model = SentenceTransformer(model_name)

    def embed(texts):
        vecs = model.encode(list(texts), batch_size=batch_size, normalize_embeddings=True,
                            show_progress_bar=False)
        return [[float(x) for x in v] for v in vecs]
    embed.name = model_name
    return embed


def hashing(dim=256):
    def embed(texts):
        out = []
        for t in texts:
            v = [0.0] * dim
            for tok in _TOKEN.findall(t.lower()):
                h = int(hashlib.md5(tok.encode("utf-8")).hexdigest(), 16)
                v[h % dim] += 1.0 if (h >> 1) % 2 == 0 else -1.0
            n = math.sqrt(sum(x * x for x in v))
            out.append([x / n for x in v] if n else v)
        return out
    embed.name = f"hashing-smoke-{dim}"
    return embed
