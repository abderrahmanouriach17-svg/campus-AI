"""Vocabulaire mot -> identifiant, construit sur le train uniquement."""
import json
from collections import Counter
from pathlib import Path

from src.nlp.preprocess import tokenize

PAD, UNK = 0, 1
PAD_TOKEN, UNK_TOKEN = "<pad>", "<unk>"  # "<" est retiré par tokenize : aucune collision


class Vocabulary:
    def __init__(self, tokens, max_len=32):
        """tokens : liste ordonnée, l'indice est l'identifiant. Utiliser build() ou load()."""
        if list(tokens[:2]) != [PAD_TOKEN, UNK_TOKEN]:
            raise ValueError("Les deux premiers tokens doivent être <pad> et <unk>")
        if max_len < 1:
            raise ValueError("max_len doit être >= 1")
        self.tokens = list(tokens)
        self.max_len = max_len  # sauvegardé : même troncature à l'inférence
        self.token2id = {t: i for i, t in enumerate(self.tokens)}

    def __len__(self):
        return len(self.tokens)

    @classmethod
    def build(cls, train_texts, min_freq=1, max_len=32):
        counts = Counter(t for text in train_texts for t in tokenize(text))
        # Tri par fréquence puis alphabétique : mêmes identifiants à chaque exécution.
        words = sorted((t for t, n in counts.items() if n >= min_freq),
                       key=lambda t: (-counts[t], t))
        return cls([PAD_TOKEN, UNK_TOKEN, *words], max_len)

    def encode(self, text):
        """Identifiants tronqués à max_len ; [UNK] si la séquence est vide (jamais de longueur 0)."""
        ids = [self.token2id.get(t, UNK) for t in tokenize(text)[:self.max_len]]
        return ids or [UNK]

    def save(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        data = {"max_len": self.max_len, "tokens": self.tokens}
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    @classmethod
    def load(cls, path):
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(data["tokens"], data["max_len"])
