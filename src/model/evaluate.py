"""Évaluation du BiLSTM : accuracy, precision, recall, macro-F1, F1 par classe, matrice de confusion.

    python -m src.model.evaluate               # validation (par défaut)
    python -m src.model.evaluate --split test  # évaluation FINALE : une seule fois, à la fin

Ne jamais modifier le modèle ni le seuil après avoir regardé le résultat sur test.
"""
import argparse
import json
from pathlib import Path

import pandas as pd
import torch
from sklearn.metrics import (accuracy_score, classification_report, confusion_matrix,
                             precision_recall_fscore_support)

from src.model.predict import IntentPredictor
from src.nlp.dataset import ROOT, load_label_map, read_split


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=["val", "test"], default="val")
    parser.add_argument("--models-dir", default=str(ROOT / "models"))
    args = parser.parse_args()

    predictor = IntentPredictor(models_dir=args.models_dir)
    data = read_split(args.split)
    labels = list(load_label_map())
    predicted = [predictor.predict(t, top_k=1)["intent"] for t in data["text"]]
    truth = data["intent"].tolist()

    precision, recall, f1, _ = precision_recall_fscore_support(
        truth, predicted, labels=labels, average="macro", zero_division=0)
    metrics = {"split": args.split, "n": len(truth),
               "accuracy": accuracy_score(truth, predicted),
               "precision_macro": precision, "recall_macro": recall, "f1_macro": f1}

    # Comparaison avec la baseline TF-IDF si elle a été entraînée (python -m src.model.baseline_tfidf).
    baseline_path = ROOT / "models" / "baseline_tfidf.joblib"
    if baseline_path.exists():
        import joblib
        base_pred = joblib.load(baseline_path).predict(data["text"])
        metrics["baseline_accuracy"] = accuracy_score(truth, base_pred)
        metrics["baseline_f1_macro"] = precision_recall_fscore_support(
            truth, base_pred, labels=labels, average="macro", zero_division=0)[2]

    reports = ROOT / "reports"
    reports.mkdir(exist_ok=True)
    report = classification_report(truth, predicted, labels=labels, zero_division=0, output_dict=True)
    matrix = pd.DataFrame(confusion_matrix(truth, predicted, labels=labels), index=labels, columns=labels)
    matrix.to_csv(reports / f"bilstm_confusion_{args.split}.csv")
    (reports / f"bilstm_metrics_{args.split}.json").write_text(
        json.dumps({"summary": metrics, "per_class": report}, indent=2), encoding="utf-8")

    print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in metrics.items()})
    print(classification_report(truth, predicted, labels=labels, zero_division=0))

    try:  # image de la matrice de confusion (matplotlib est déjà utilisé par l'EDA)
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(12, 10))
        ax.imshow(matrix.values, cmap="Blues")
        ax.set_xticks(range(len(labels)), labels, rotation=90, fontsize=7)
        ax.set_yticks(range(len(labels)), labels, fontsize=7)
        ax.set_xlabel("Prédit"); ax.set_ylabel("Réel")
        ax.set_title(f"Matrice de confusion BiLSTM ({args.split})")
        fig.tight_layout()
        fig.savefig(reports / f"bilstm_confusion_{args.split}.png", dpi=120)
    except ImportError:
        print("matplotlib absent : image de la matrice non générée (le CSV l'est).")


if __name__ == "__main__":
    main()
