"""IntentDataset et DataLoaders PyTorch.

Préparer les artefacts depuis la racine du projet : python -m src.nlp.dataset
"""
import json
from pathlib import Path

import pandas as pd
import torch
from torch.nn.utils.rnn import pad_sequence
from torch.utils.data import DataLoader, Dataset

from src.nlp.augment import augment
from src.nlp.vocab import PAD, UNK, Vocabulary

ROOT = Path(__file__).resolve().parents[2]


def load_label_map(path=ROOT / "configs" / "intents.json"):
    """{intention: numéro}, dans l'ordre de intents.json (stable)."""
    config = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    return {item["name"]: i for i, item in enumerate(config["intents"])}


def read_split(name, data_dir=ROOT / "data" / "processed"):
    return pd.read_csv(Path(data_dir) / f"{name}.csv", encoding="utf-8-sig")


class IntentDataset(Dataset):
    def __init__(self, texts, intents, vocab, label2id, unk_prob=0.0):
        """unk_prob > 0 (train seulement) : remplace des mots par UNK pour entraîner son embedding."""
        unknown = set(intents) - set(label2id)
        if unknown:
            raise ValueError(f"Intentions absentes de intents.json : {sorted(map(str, unknown))}")
        self.sequences = [vocab.encode(t) for t in texts]
        self.labels = [label2id[i] for i in intents]
        self.unk_prob = unk_prob

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, index):
        ids = torch.tensor(self.sequences[index], dtype=torch.long)
        if self.unk_prob:
            ids[torch.rand(len(ids)) < self.unk_prob] = UNK
        return ids, self.labels[index]


def _pad(sequences):
    lengths = torch.tensor([len(s) for s in sequences], dtype=torch.long)
    return pad_sequence(sequences, batch_first=True, padding_value=PAD), lengths


def encode_batch(texts, vocab):
    """Pour l'inférence : (input_ids [B, L], lengths [B]), comme à l'entraînement."""
    return _pad([torch.tensor(vocab.encode(t), dtype=torch.long) for t in texts])


def collate(batch):
    sequences, labels = zip(*batch)
    input_ids, lengths = _pad(sequences)
    return {"input_ids": input_ids, "lengths": lengths,
            "labels": torch.tensor(labels, dtype=torch.long)}


def create_dataloaders(data_dir=ROOT / "data" / "processed", batch_size=32,
                       n_augment=1, unk_prob=0.05, max_len=32, seed=42):
    """Renvoie (loaders, vocab, label2id). Augmentation et UNK : train uniquement."""
    label2id = load_label_map()
    splits = {name: read_split(name, data_dir) for name in ("train", "val", "test")}
    vocab = Vocabulary.build(splits["train"]["text"], max_len=max_len)

    loaders = {}
    for name, frame in splits.items():
        texts, intents = frame["text"].tolist(), frame["intent"].tolist()
        train = name == "train"
        if train and n_augment:
            texts, intents = augment(texts, intents, n=n_augment, seed=seed)
        data = IntentDataset(texts, intents, vocab, label2id, unk_prob if train else 0.0)
        loaders[name] = DataLoader(
            data, batch_size=batch_size, shuffle=train, collate_fn=collate,
            generator=torch.Generator().manual_seed(seed) if train else None)
    return loaders, vocab, label2id


def main():
    loaders, vocab, label2id = create_dataloaders()
    models = ROOT / "models"
    vocab.save(models / "vocab.json")
    (models / "labels.json").write_text(json.dumps(label2id, indent=2), encoding="utf-8")
    batch = next(iter(loaders["train"]))
    print(f"vocab={len(vocab)} intentions={len(label2id)}")
    print({name: len(loader.dataset) for name, loader in loaders.items()})
    print({key: tuple(value.shape) for key, value in batch.items()})


if __name__ == "__main__":
    main()
