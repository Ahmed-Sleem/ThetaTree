"""The dynamic r scorer (vision v4, spec §5). Torch is imported only when a model is built.

Structure (one model, trained end to end):
  message i -> P_i = tanh(Linear(embedding_i))                     (small projection, 384 -> 16)
  messages 0..t -> causal sequence layer -> state S_t, width 32   (GRU hidden 32, or Mamba-style block state 16)
  pair (i, t):  z = w . tanh(P_i + U S_t + E_age[bucket(t-i)]) + b + wl * log_length_i
  output r_hat(i, t) = 10 * sigmoid(z)                              (always 0..10)

Causality: S_t uses messages 0..t only; the pair (i, t) uses P_i (message i), S_t and the age t-i.
So r_hat(i, t) never depends on a message after t. tests/test_dyn_model.py checks this.
The whole (n, n) matrix is computed in one pass; entries with i > t are ignored by the loss.
"""


def build_scorer(arch, d_in=384, proj=16, width=32, state=16, dropout=0.2):
    """arch 'gru': GRU with hidden 32 (spec §5 baseline).
    arch 'mamba': Mamba-style selective block, state 16, width 32 (spec §5)."""
    import torch
    import torch.nn as nn
    from thetatree.dyn_protocol import N_AGE_BUCKETS

    class SelectiveBlock(nn.Module):
        """Mamba-style selective state-space block (simplified, sequential loop; not the CUDA kernel).
        Input x (width-dim after projection). Hidden state h_t has `state` dims. The forget gate
        a_t depends on x_t (selective). Output y_t = C h_t * silu(z_t), width dims."""

        def __init__(self, d_in_block, width, state):
            super().__init__()
            self.inp = nn.Linear(d_in_block, width)        # to width
            self.wa = nn.Linear(width, state)              # selective gate a_t
            self.wb = nn.Linear(width, state)              # write B x_t
            self.wz = nn.Linear(width, width)              # output gate z_t
            self.C = nn.Linear(state, width)               # read C h_t
            self.state = state

        def forward(self, x):  # x: (1, n, d_in_block)
            u = self.inp(x)[0]                             # (n, width)
            a = torch.sigmoid(self.wa(u))                  # (n, state)
            b = self.wb(u)                                 # (n, state)
            g = torch.nn.functional.silu(self.wz(u))       # (n, width)
            h = u.new_zeros(self.state)
            outs = []
            for t in range(u.shape[0]):
                h = a[t] * h + (1 - a[t]) * b[t]
                outs.append(self.C(h) * g[t])
            return torch.stack(outs, dim=0)[None]          # (1, n, width): output t uses inputs 0..t

    class Scorer(nn.Module):
        def __init__(self):
            super().__init__()
            self.arch = arch
            self.proj = nn.Linear(d_in, proj)
            self.drop = nn.Dropout(dropout)
            if arch == "gru":
                self.seq = nn.GRU(proj + 1, width, batch_first=True)   # hidden 32
            elif arch == "mamba":
                self.seq = SelectiveBlock(proj + 1, width, state)       # state 16, width 32
            else:
                raise ValueError(f"unknown arch {arch}")
            self.u = nn.Linear(width, proj)
            self.age_emb = nn.Embedding(N_AGE_BUCKETS, proj)            # age bucket input
            self.out = nn.Linear(proj, 1)
            self.wl = nn.Parameter(torch.zeros(1))                      # log length input

        def forward(self, E, L, age):
            # E: (n, d_in) embeddings; L: (n,) log(1+words)/5; age: (n, n) long buckets, age[t, i]
            P = self.drop(torch.tanh(self.proj(E)))            # (n, proj): message i
            x = torch.cat([P, L[:, None]], dim=1)[None]         # (1, n, proj+1)
            if self.arch == "gru":
                S, _ = self.seq(x)
            else:
                S = self.seq(x)
            S = S[0]                                            # (n, width): state s_t
            US = self.u(S)                                      # (n, proj), row t
            hid = torch.tanh(P[None, :, :] + US[:, None, :] + self.age_emb(age))  # (n, n, proj)
            z = self.out(hid).squeeze(-1) + self.wl * L[None, :]
            return 10.0 * torch.sigmoid(z)                      # (n, n), [t, i]

    return Scorer()


def build_top_encoder(name, n_frozen_layers):
    """Run 2 encoder: MiniLM with the first `n_frozen_layers` transformer layers frozen and the
    rest trainable; mean pooling. The output layer (MLM head) is not loaded (bare encoder).
    Heavy: needs transformers (Kaggle has it). Tested with a tiny random BERT, no download."""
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
