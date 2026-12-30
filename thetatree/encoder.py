"""Frozen MiniLM encoder with its output layer removed (scorer design, round 2).

all-MiniLM-L6-v2 is a 6-layer transformer. Loading it with AutoModel gives the bare
encoder: no masked-language-model head and no classifier. We keep only the token
vectors and apply mean pooling (masked average over real tokens). The result is a
384-dimensional vector per message. All encoder weights are frozen.

Heavy imports (torch, transformers) happen only inside load_frozen_minilm, so the
rest of the package and its tests run without them.
"""
import numpy as np

MINILM = "sentence-transformers/all-MiniLM-L6-v2"


def mean_pool(token_vectors, attention_mask):
    """Masked mean over tokens. token_vectors: (B, T, D); attention_mask: (B, T) of 0/1."""
    tv = np.asarray(token_vectors, dtype=float)
    m = np.asarray(attention_mask, dtype=float)[..., None]
    return (tv * m).sum(axis=1) / np.clip(m.sum(axis=1), 1e-9, None)


def load_frozen_minilm(name=MINILM, batch_size=64, max_length=256):
    """Return embed(texts) -> (N, 384) float array of unit vectors. Encoder frozen, no output head."""
    import torch
    from transformers import AutoModel, AutoTokenizer

    tok = AutoTokenizer.from_pretrained(name)
    model = AutoModel.from_pretrained(name)  # bare encoder: no MLM / classifier head
    model.eval()
    for p in model.parameters():
        p.requires_grad = False

    def embed(texts):
        texts = list(texts)
        parts = []
        with torch.no_grad():
            for i in range(0, len(texts), batch_size):
                enc = tok(texts[i:i + batch_size], padding=True, truncation=True,
                          max_length=max_length, return_tensors="pt")
                hidden = model(**enc).last_hidden_state.numpy()
                parts.append(mean_pool(hidden, enc["attention_mask"].numpy()))
        vecs = np.concatenate(parts, axis=0)
        return vecs / np.clip(np.linalg.norm(vecs, axis=1, keepdims=True), 1e-12, None)

    embed.name = name
    return embed
