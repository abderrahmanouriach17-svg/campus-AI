"""Référence TF-IDF + régression logistique, à comparer avec le BiLSTM.

python -m src.model.baseline_tfidf          # évalue sur validation
python -m src.model.baseline_tfidf --test   # évaluation finale, une seule fois
"""
import argparse

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support
from sklearn.pipeline import Pipeline

from src.nlp.dataset import ROOT, load_label_map, read_split
from src.nlp.preprocess import tokenize


def train_baseline(texts, intents):
    model = Pipeline([
        ("tfidf", TfidfVectorizer(tokenizer=tokenize, lowercase=False, token_pattern=None,
                                  ngram_range=(1, 2), sublinear_tf=True)),
        ("clf", LogisticRegression(C=10, max_iter=1000)),
    ])
    return model.fit(texts, intents)


def evaluate(model, texts, intents, labels):
    predicted = model.predict(texts)
    precision, recall, f1, _ = precision_recall_fscore_support(
        intents, predicted, labels=labels, average="macro", zero_division=0)
    metrics = {"accuracy": accuracy_score(intents, predicted),
               "precision_macro": precision, "recall_macro": recall, "f1_macro": f1}
    matrix = pd.DataFrame(confusion_matrix(intents, predicted, labels=labels),
                          index=labels, columns=labels)
    return metrics, matrix


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true", help="évaluer sur test au lieu de val")
    split = "test" if parser.parse_args().test else "val"

    train, data = read_split("train"), read_split(split)
    model = train_baseline(train["text"], train["intent"])
    metrics, matrix = evaluate(model, data["text"], data["intent"], list(load_label_map()))

    (ROOT / "models").mkdir(exist_ok=True)
    (ROOT / "reports").mkdir(exist_ok=True)
    joblib.dump(model, ROOT / "models" / "baseline_tfidf.joblib")
    matrix.to_csv(ROOT / "reports" / f"baseline_confusion_{split}.csv")
    print(split, {name: round(float(value), 4) for name, value in metrics.items()})


if __name__ == "__main__":
    main()
