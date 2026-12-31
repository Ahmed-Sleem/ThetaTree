# Architecture options for the growing model (round 7, for discussion; NOT decided)

Plain words. The user decides. Nothing here is implemented except the provisional block in `thetatree/dyn_model.py`.

## 1. What the model must do (user, round 7)
- At step t the model sees messages 0..t (never later ones).
- It outputs t numbers: one current score for every message so far. Step 1: one number. Step 2: two. Step t: t numbers.
- The input grows too. Each step, the old scores can change because a new message arrived.
- Embeddings and scores are produced again at each step. The input and output size change with t, so the architecture must allow variable size.
- The training target for step t is r(i, t) for every i <= t (the labeller's usefulness score, see spec §2). The labeller sees future messages; the model does not.
- Only one model is tested. GRU is removed.

## 2. Hard constraint (why bidirectional is out)
A bidirectional model reads the whole sequence, so at step t it would see messages after t. That breaks the prefix protocol. Any model that re-reads the past at each step is allowed, as long as it is causal (a causal mask, or a recurrence that stops at t). Causal masks let a model process each new token once and keep its outputs final (vLLM streaming blog, https://vllm.ai/blog/2026-01-31-streaming-realtime). Bidirectional attention "requires access to the complete input sequence before producing outputs", which is incompatible with streaming.

## 3. Options (all causal)
**A. Causal self-attention over all messages, re-run each step (recommended for discussion).**
At step t, every message i <= t is a token with its embedding, its age, its length and its previous score. A small causal Transformer (1–2 layers, width 32) runs over 0..t and outputs one score per message. This is the user's "run it again to give outputs to older messages taking in the new ones too", done causally. It keeps each message's identity, so no information is squeezed into one vector.
- Size: about 5–20k parameters for width 32, 1–2 layers. Within the 50k limit.
- Cost: step t costs about t^2 attention; a 680-message conversation is about 1e8 operations per conversation. Fine on CPU.
- Caching (KV cache) can avoid recomputing old keys: see https://machinelearningmastery.com/using-a-transformer-model-from-training-to-inference/ .

**B. Graph message passing (the user's graph idea).**
Nodes = messages. A new node is added each step. Edges = which messages can influence which (all pairs, or pairs with a similarity or time rule). Scores are node values updated by message passing. When a new node arrives, the old node values change. This is option A with a chosen edge structure. The edge rule must be causal (it uses only messages 0..t). Decision needed: all-pairs (same as A) or a similarity/time rule.

**C. Transformer-XL style memory (cache past states, add segments).**
Caches the hidden states of earlier segments and reuses them as context (https://aclanthology.org/P19-1285.pdf). Useful when the conversation is very long. For 680 messages, option A already fits, so this adds complexity without a clear need now.

**D. Set / Perceiver style (fixed latent bottleneck).**
Old messages are compressed into a fixed set of latent vectors that the new message reads and updates (Perceiver: https://arxiv.org/html/2103.03206v1.pdf). Set Transformers are permutation-invariant (https://arxiv.org/abs/1810.00825), so order (age) must be added as an input. Smaller and cheaper, but it loses individual old messages, which is what the user wants to keep.

**E. Single state (GRU or Mamba-style, the current provisional block).**
One state vector summarises the whole past, and the head scores each old message from that state plus its own embedding. Small and simple. Weakness: all history is squeezed into one vector, so individual old messages can blur. It is also the design the user has rejected in the new round.

**Input feedback (applies to A, B, D).** At step t each message's previous score (from step t-1) can be an input. This is the "one node's new number updates the others" idea. Risk: during training the model should use its own predicted scores or the labels (teacher forcing); using labels during training and its own scores at test is a known mismatch (exposure bias). Decision needed.

## 4. Recommendation for discussion
Option A with the previous score as input (one round of feedback per step), small width 32, 1–2 layers, causal mask. It matches the requirement closely, keeps individual old messages, and stays small. Option B is the same idea with a chosen edge rule. Option E is the current provisional block and should be compared against A, not used alone.

## 5. Questions for the user
1. Labeller lookahead: how many future messages does it see (1, 2, 3 ... or all later messages up to a cap)?
2. Output format for the labeller: one score per old message per step (as now), with reasons?
3. Architecture: A, B, C, D, or E (or compare two)?
4. Previous score as input: yes or no?
5. Edge rule for B (if chosen): all pairs, or similarity/time?
6. The labelling agent is running with the OLD rule (context of 20 plus 10). Stop it now, or let it finish conversation by conversation for reference only? (I cannot stop it; that is your call.)
