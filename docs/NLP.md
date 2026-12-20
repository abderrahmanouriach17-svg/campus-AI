# Pipeline NLP

Toutes les commandes se lancent depuis la racine du projet.

    pip install -r requirements.txt
    python -m src.nlp.dataset            # crée models/vocab.json et models/labels.json
    python -m src.model.baseline_tfidf   # référence, évaluée sur validation
    python -m pytest -q tests

## Entraînement (Soufiane)

```python
from src.nlp.dataset import create_dataloaders
from src.nlp.vocab import PAD

loaders, vocab, label2id = create_dataloaders(batch_size=32)
for batch in loaders["train"]:
    batch["input_ids"]  # [B, L], int64, padding à droite avec PAD=0
    batch["lengths"]    # [B], int64, sur CPU, toujours >= 1
    batch["labels"]     # [B], int64
```

- Modèle : `nn.Embedding(len(vocab), dim, padding_idx=PAD)`, `len(label2id)` sorties.
- Avant le LSTM : `pack_padded_sequence(x, lengths.cpu(), batch_first=True, enforce_sorted=False)`.
- Sauvegarder `vocab.json` et `labels.json` avec les poids : ils vont ensemble.

## Inférence (prédicteur, backend)

```python
from src.nlp.dataset import encode_batch
from src.nlp.vocab import Vocabulary, UNK

vocab = Vocabulary.load("models/vocab.json")
input_ids, lengths = encode_batch([text], vocab)
all_unknown = bool((input_ids == UNK).all())  # à traiter comme hors périmètre
```

Passer le texte brut : le prétraitement est fait par `encode_batch`. Les numéros de
classes se relisent dans `models/labels.json`.

## Choix

- Accents et ponctuation supprimés, mots interrogatifs conservés.
- Vocabulaire construit sur le train original uniquement.
- Augmentation (articles retirés, « svp ») et mots remplacés par UNK (5 %) : train uniquement.
