"""Tests du BiLSTM : forme des sorties, pooling sans influence du padding, contrat du prédicteur."""
import json

import torch

from src.model.bilstm import BiLSTMClassifier


def test_forward_shape():
    model = BiLSTMClassifier(vocab_size=50, num_classes=5, embed_dim=8, hidden_dim=8)
    ids = torch.tensor([[2, 3, 4, 0], [5, 6, 0, 0]])
    lengths = torch.tensor([3, 2])
    assert model(ids, lengths).shape == (2, 5)


def test_padding_does_not_change_output():
    torch.manual_seed(0)
    model = BiLSTMClassifier(vocab_size=50, num_classes=5, embed_dim=8, hidden_dim=8).eval()
    short = model(torch.tensor([[2, 3, 4]]), torch.tensor([3]))
    padded = model(torch.tensor([[2, 3, 4, 0, 0, 0]]), torch.tensor([3]))
    assert torch.allclose(short, padded, atol=1e-5)


def test_predictor_contract(tmp_path):
    from src.model.predict import IntentPredictor
    from src.nlp.dataset import load_label_map
    from src.nlp.vocab import Vocabulary

    label2id = load_label_map()
    vocab = Vocabulary.build(["quand est l'examen", "bonjour"])
    config = {"vocab_size": len(vocab), "num_classes": len(label2id), "embed_dim": 8,
              "hidden_dim": 8, "num_layers": 1, "dropout": 0.0}
    model = BiLSTMClassifier(len(vocab), len(label2id), 8, 8, 1, 0.0)
    torch.save(model.state_dict(), tmp_path / "bilstm.pt")
    vocab.save(tmp_path / "vocab.json")
    (tmp_path / "labels.json").write_text(json.dumps(label2id))
    (tmp_path / "config.json").write_text(json.dumps(config))
    (tmp_path / "threshold.json").write_text(json.dumps({"threshold": 0.5}))

    predictor = IntentPredictor(models_dir=tmp_path)
    result = predictor.predict("quand est l'examen", top_k=3)
    assert set(result) == {"intent", "category", "confidence", "top_k", "is_oos"}
    assert len(result["top_k"]) == 3 and 0.0 <= result["confidence"] <= 1.0
    assert predictor.predict("zzzz qqqq")["is_oos"] is True  # tous les mots inconnus
