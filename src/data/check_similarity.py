
import pandas as pd
from rapidfuzz import fuzz
from itertools import combinations

FILES = {
    "train": "data/processed/train.csv",
    "val": "data/processed/val.csv",
    "test": "data/processed/test.csv"
}

datasets = {}

for name, path in FILES.items():
    df = pd.read_csv(path)
    datasets[name] = df.dropna(subset=["text"]).copy()
    datasets[name]["text"] = datasets[name]["text"].astype(str).str.strip()

threshold = 90

print("========== QUASI-DOUBLONS ==========")

for (name_a, df_a), (name_b, df_b) in combinations(datasets.items(), 2):
    matches = []

    for _, row_a in df_a.iterrows():
        for _, row_b in df_b.iterrows():

            score = fuzz.ratio(
                row_a["text"].lower(),
                row_b["text"].lower()
            )

            if score >= threshold:
                matches.append((score, row_a, row_b))

    print(f"\n{name_a.upper()} - {name_b.upper()}")
    print("Nombre de similarités :", len(matches))

    for score, row_a, row_b in matches[:10]:
        print(f"\nScore : {score:.2f}%")
        print("Question 1 :", row_a["text"])
        print("Intent 1 :", row_a["intent"])
        print("Question 2 :", row_b["text"])
        print("Intent 2 :", row_b["intent"])

print("\nAnalyse terminée.")
