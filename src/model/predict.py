"""Prédiction d'intention (contrat : docs/CONTRACT.md, section 4).

    from src.model.predict import IntentPredictor
    predictor = IntentPredictor(models_dir="models")
    predictor.predict("quand est l'examen de maths ?", top_k=3)
"""
import json
from pathlib import Path

import torch

from src.model.bilstm import BiLSTMClassifier
from src.nlp.dataset import ROOT, encode_batch
from src.nlp.vocab import UNK, Vocabulary

OOS_INTENT = "out_of_scope"
REQUIRED_FILES = ("bilstm.pt", "vocab.json", "labels.json", "config.json", "threshold.json")


class IntentPredictor:
    def __init__(self, models_dir="models"):
        models_dir = Path(models_dir)
        if not models_dir.is_absolute() and not models_dir.exists():
            models_dir = ROOT / models_dir
        missing = [name for name in REQUIRED_FILES if not (models_dir / name).exists()]
        if missing:
            raise FileNotFoundError(
                f"Artefacts manquants dans {models_dir} : {missing}. "
                "Lancez d'abord : python -m src.model.train")

        read = lambda name: json.loads((models_dir / name).read_text(encoding="utf-8"))
        config = read("config.json")
        label2id = read("labels.json")
        self.threshold = float(read("threshold.json")["threshold"])
        self.vocab = Vocabulary.load(models_dir / "vocab.json")
        self.id2label = {i: name for name, i in label2id.items()}

        intents = json.loads((ROOT / "configs" / "intents.json").read_text(encoding="utf-8-sig"))
        self.category_of = {item["name"]: item["category"] for item in intents["intents"]}

        self.model = BiLSTMClassifier(
            config["vocab_size"], config["num_classes"], config["embed_dim"],
            config["hidden_dim"], config.get("num_layers", 1), config["dropout"])
        # CPU forcé : le déploiement (Streamlit Community Cloud) n'a pas de GPU.
        self.model.load_state_dict(
            torch.load(models_dir / "bilstm.pt", map_location="cpu", weights_only=True))
        self.model.eval()

    @torch.no_grad()
    def predict(self, text, top_k=3):
        input_ids, lengths = encode_batch([text or ""], self.vocab)
        all_unknown = bool((input_ids == UNK).all())  # aucun mot connu -> hors périmètre

        probs = torch.softmax(self.model(input_ids, lengths), dim=1)[0]
        k = max(1, min(int(top_k), probs.numel()))
        scores, ids = probs.topk(k)
        top = [{"intent": self.id2label[int(i)],
                "category": self.category_of[self.id2label[int(i)]],
                "confidence": float(s)} for s, i in zip(scores, ids)]

        best = top[0]
        return {"intent": best["intent"], "category": best["category"],
                "confidence": best["confidence"], "top_k": top,
                "is_oos": all_unknown or best["intent"] == OOS_INTENT}
