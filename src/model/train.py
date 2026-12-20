"""Entraînement du BiLSTM.

Depuis la racine du projet :
    python -m src.model.train
    python -m src.model.train --epochs 60 --hidden-dim 192

Le test n'est JAMAIS utilisé ici. Le seuil de confiance est calculé sur la validation.
Artefacts écrits dans models/ : bilstm.pt, vocab.json, labels.json, config.json,
threshold.json, metrics_val.json, history.json.
"""
import argparse
import json
import random
from pathlib import Path

import numpy as np
import torch
from sklearn.metrics import accuracy_score, f1_score
from torch import nn

from src.model.bilstm import BiLSTMClassifier
from src.nlp.dataset import ROOT, create_dataloaders


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


@torch.no_grad()
def collect(model, loader, device):
    """Renvoie (probabilités [N, C], labels [N]) sur un DataLoader."""
    model.eval()
    probs, labels = [], []
    for batch in loader:
        logits = model(batch["input_ids"].to(device), batch["lengths"])
        probs.append(torch.softmax(logits, dim=1).cpu())
        labels.append(batch["labels"])
    return torch.cat(probs).numpy(), torch.cat(labels).numpy()


def choose_threshold(probs, labels, target_accuracy=0.95, default=0.5):
    """Plus petit seuil dont les prédictions acceptées ont une accuracy >= cible (VALIDATION)."""
    confidence, predicted = probs.max(axis=1), probs.argmax(axis=1)
    for threshold in np.arange(0.30, 0.951, 0.05):
        accepted = confidence >= threshold
        if accepted.sum() < 0.5 * len(labels):  # on ne rejette pas plus de la moitié des questions
            break
        if (predicted[accepted] == labels[accepted]).mean() >= target_accuracy:
            return round(float(threshold), 2)
    return default


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--epochs", type=int, default=60)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--embed-dim", type=int, default=100)
    parser.add_argument("--hidden-dim", type=int, default=128)
    parser.add_argument("--dropout", type=float, default=0.3)
    parser.add_argument("--patience", type=int, default=10)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--models-dir", default=str(ROOT / "models"))
    args = parser.parse_args()

    set_seed(args.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    loaders, vocab, label2id = create_dataloaders(batch_size=args.batch_size, seed=args.seed, n_augment=3)

    model = BiLSTMClassifier(len(vocab), len(label2id), args.embed_dim,
                             args.hidden_dim, dropout=args.dropout).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr, weight_decay=1e-4)
    criterion = nn.CrossEntropyLoss()

    models_dir = Path(args.models_dir)
    models_dir.mkdir(parents=True, exist_ok=True)

    best_f1, best_epoch, history = -1.0, 0, []
    for epoch in range(1, args.epochs + 1):
        model.train()
        total_loss = 0.0
        for batch in loaders["train"]:
            optimizer.zero_grad()
            logits = model(batch["input_ids"].to(device), batch["lengths"])
            loss = criterion(logits, batch["labels"].to(device))
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            optimizer.step()
            total_loss += loss.item() * len(batch["labels"])
        train_loss = total_loss / len(loaders["train"].dataset)

        probs, labels = collect(model, loaders["val"], device)
        predicted = probs.argmax(axis=1)
        val_acc = accuracy_score(labels, predicted)
        val_f1 = f1_score(labels, predicted, average="macro", zero_division=0)
        history.append({"epoch": epoch, "train_loss": train_loss,
                        "val_accuracy": val_acc, "val_macro_f1": val_f1})
        print(f"epoch {epoch:3d} | loss {train_loss:.4f} | val acc {val_acc:.4f} | val macro-F1 {val_f1:.4f}")

        if val_f1 > best_f1:
            best_f1, best_epoch = val_f1, epoch
            torch.save(model.state_dict(), models_dir / "bilstm.pt")
        elif epoch - best_epoch >= args.patience:
            print(f"Arrêt anticipé (pas d'amélioration depuis {args.patience} époques).")
            break

    # Rechargement du meilleur modèle, puis seuil de confiance choisi sur la VALIDATION.
    model.load_state_dict(torch.load(models_dir / "bilstm.pt", map_location=device))
    probs, labels = collect(model, loaders["val"], device)
    threshold = choose_threshold(probs, labels)

    vocab.save(models_dir / "vocab.json")
    (models_dir / "labels.json").write_text(json.dumps(label2id, indent=2), encoding="utf-8")
    config = {"vocab_size": len(vocab), "num_classes": len(label2id), "embed_dim": args.embed_dim,
              "hidden_dim": args.hidden_dim, "num_layers": 1, "dropout": args.dropout,
              "max_len": vocab.max_len, "seed": args.seed, "lr": args.lr,
              "batch_size": args.batch_size, "best_epoch": best_epoch}
    (models_dir / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")
    (models_dir / "threshold.json").write_text(
        json.dumps({"threshold": threshold, "chosen_on": "validation"}, indent=2), encoding="utf-8")
    (models_dir / "history.json").write_text(json.dumps(history, indent=2), encoding="utf-8")
    (models_dir / "metrics_val.json").write_text(json.dumps(
        {"best_epoch": best_epoch, "val_macro_f1": best_f1,
         "val_accuracy": accuracy_score(labels, probs.argmax(axis=1))}, indent=2), encoding="utf-8")
    print(f"Meilleure époque : {best_epoch} (val macro-F1 {best_f1:.4f}) | seuil de confiance : {threshold}")
    print(f"Artefacts enregistrés dans {models_dir}")


if __name__ == "__main__":
    main()
