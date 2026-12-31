"""Q: Does the run-2 encoder freeze layers 1-5 and train layer 6 only? (tiny random BERT, no download)"""
import pytest

torch = pytest.importorskip("torch")
transformers = pytest.importorskip("transformers")
from thetatree import dyn_model as MOD  # noqa: E402


def test_top_layer_is_the_only_trainable_encoder_part(tmp_path):
    cfg = transformers.BertConfig(vocab_size=50, hidden_size=16, num_hidden_layers=6,
                                  num_attention_heads=2, intermediate_size=32)
    path = tmp_path / "tiny"
    transformers.BertModel(cfg).save_pretrained(path)
    enc = MOD.build_top_encoder(str(path), n_frozen_layers=5)
    layers = enc.model.encoder.layer
    for i, layer in enumerate(layers):
        flags = {p.requires_grad for p in layer.parameters()}
        assert flags == ({i >= 5}), (i, flags)
    emb_flags = {p.requires_grad for p in enc.model.embeddings.parameters()}
    assert emb_flags == {False}
    ids = torch.tensor([[1, 2, 3, 0]])
    mask = torch.tensor([[1, 1, 1, 0]])
    out = enc(ids, mask)
    assert out.shape == (1, 16)
    assert torch.allclose(out.norm(dim=-1), torch.ones(1), atol=1e-5)
