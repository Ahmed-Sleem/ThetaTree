"""The v4 scorer: causal re-run attention (LOCKED in round 7, see research/VISION_V4_SPEC.md §5,
research/ARCH_OPTIONS_V5.md §3A, research/DECISIONS.md D63).

At step t the model sees messages 0..t only and outputs one score for EVERY message i <= t:
  1. token_j (for j <= t) = Linear(MiniLM embedding_j) + w_len * log(1+words_j)/5 + AgeEmb[bucket(t - j)]
     (the age bucket is relative to the current step t, so it changes at every step)
  2. a small Transformer encoder (2 layers, width 32, 2 heads, FFN 64, dropout 0.2) runs over tokens 0..t.
     Inside the prefix, attention is full (all of 0..t is past at step t). Tokens after t are masked out.
  3. head: r_hat(i, t) = 10 * sigmoid(Linear(h_i)), always 0..10.
No previous score is fed back (decided round 7). Each step is a full re-run, so old scores can change.

Causality: row t of the output uses messages 0..t only. tests/test_dyn_model.py checks this.
Padding: for batching, several steps are computed together with a key mask; padded keys never
affect real outputs (tests check it).

Torch is imported only when a model is built. build_top_encoder (run 2, MiniLM top layer) is kept.
"""

AGE_EDGES = [1, 2, 3, 5, 9, 17, 33, 65, 129, 257]  # must match thetatree/dyn_protocol.py


def build_scorer(arch="attn", d_in=384, width=32, heads=2, ffn=64, layers=2, dropout=0.2, chunk=32):
    """The locked model. arch must be 'attn'. chunk = number of steps computed together (memory)."""
    import torch
    import torch.nn as nn
    from thetatree.dyn_protocol import N_AGE_BUCKETS

    if arch != "attn":
        raise ValueError(f"unknown arch {arch}: only 'attn' is kept (locked round 7)")

    class RerunAttention(nn.Module):
        def __init__(self):
            super().__init__()
            self.chunk = chunk
            self.inp = nn.Linear(d_in, width)
            self.len_w = nn.Parameter(torch.zeros(1))
            self.age_emb = nn.Embedding(N_AGE_BUCKETS, width)
            self.drop = nn.Dropout(dropout)
            layer = nn.TransformerEncoderLayer(d_model=width, nhead=heads, dim_feedforward=ffn,
                                               dropout=dropout, batch_first=True, norm_first=True)
            self.enc = nn.TransformerEncoder(layer, num_layers=layers, enable_nested_tensor=False)
            self.norm = nn.LayerNorm(width)
            self.head = nn.Linear(width, 1)
            self.register_buffer("edges", torch.tensor(AGE_EDGES, dtype=torch.float32))

        def _steps(self, E, L, t_idx):
            """E: (n, d_in) embeddings, L: (n,) log length, t_idx: (B,) step numbers.
            Returns predictions (B, n) for each step; entries j > t are NaN."""
            n = E.shape[0]
            B = t_idx.shape[0]
            j = torch.arange(n, device=E.device)
            valid = j[None, :] <= t_idx[:, None]                       # (B, n): key j visible at step t
            age = (t_idx[:, None] - j[None, :]).clamp(min=0).float()    # (B, n)
            bucket = torch.bucketize(age, self.edges, right=True)       # 0..10, same as numpy searchsorted
            x = self.inp(E)[None].expand(B, n, -1)                       # (B, n, width)
            x = x + self.len_w * L[None, :, None] + self.age_emb(bucket)
            x = self.drop(x)
            h = self.enc(x, src_key_padding_mask=~valid)                 # (B, n, width)
            out = 10.0 * torch.sigmoid(self.head(self.norm(h)).squeeze(-1))  # (B, n)
            return out.masked_fill(~valid, float("nan"))

        def forward_chunks(self, E, L):
            """Yields (t_idx, out) per chunk of steps; out is (len(t_idx), n), NaN above each diagonal.
            Training backpropagates chunk by chunk (memory), see dyn_train.fit."""
            n = E.shape[0]
            for t0 in range(0, n, self.chunk):
                t_idx = torch.arange(t0, min(t0 + self.chunk, n), device=E.device)
                yield t_idx, self._steps(E, L, t_idx)

        def forward(self, E, L):
            """All steps at once (eval / small n): (n, n) with [t, i] = r_hat(i, t), NaN above the diagonal."""
            return torch.cat([out for _, out in self.forward_chunks(E, L)], dim=0)

    return RerunAttention()


def build_top_encoder(name, n_frozen_layers):
    """Run 2 encoder: MiniLM with the first `n_frozen_layers` transformer layers frozen and the
    rest trainable; mean pooling. Not wired into the runner yet (run 1 first).
    Tested with a tiny random BERT in tests/test_dyn_encoder.py (no download)."""
    import torch
    import torch.nn as nn
    from transformers import AutoModel

    model = AutoModel.from_pretrained(name)
    layers = model.encoder.layer
    for p in model.parameters():
        p.requires_grad = False
    for layer in layers[n_frozen_layers:]:
        for p in layer.parameters():
            p.requires_grad = True

    class TopEncoder(nn.Module):
        def __init__(self):
            super().__init__()
            self.model = model

        def forward(self, ids, mask):
            hidden = self.model(input_ids=ids, attention_mask=mask).last_hidden_state
            m = mask.float()[..., None]
            pooled = (hidden * m).sum(1) / m.sum(1).clamp_min(1e-9)
            return torch.nn.functional.normalize(pooled, dim=-1)

    return TopEncoder()
