
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split

# 1. Chemins
ROOT = Path(__file__).resolve().parent

INPUT_FILE = ROOT / "data" / "raw" / "dataset_raw_v5.csv"
OUTPUT_DIR = ROOT / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 2. Charger le dataset
df = pd.read_csv(INPUT_FILE, encoding="utf-8-sig")

print("Dataset initial :", len(df))

# 3. Vérifications
assert len(df) == 790, "Le dataset ne contient pas 790 questions."
assert df.isnull().sum().sum() == 0, "Valeurs manquantes détectées."

# 4. Séparation Train (70%) et Temporaire (30%)
train_df, temp_df = train_test_split(
    df,
    test_size=0.30,
    random_state=42,
    stratify=df["intent"]
)

# 5. Séparation Validation (15%) et Test (15%)
validation_df, test_df = train_test_split(
    temp_df,
    test_size=0.50,
    random_state=42,
    stratify=temp_df["intent"]
)

# 6. Sauvegarder les fichiers
train_df.to_csv(
    OUTPUT_DIR / "train.csv",
    index=False,
    encoding="utf-8-sig"
)

validation_df.to_csv(
    OUTPUT_DIR / "val.csv",
    index=False,
    encoding="utf-8-sig"
)

test_df.to_csv(
    OUTPUT_DIR / "test.csv",
    index=False,
    encoding="utf-8-sig"
)

# 7. Rapport
print("\n========== DATASET SPLIT ==========")

print("Train :", len(train_df))
print("Validation :", len(validation_df))
print("Test :", len(test_df))

print("\n--- Répartition des intentions ---")

for name, dataset in [
    ("TRAIN", train_df),
    ("VALIDATION", validation_df),
    ("TEST", test_df)
]:
    print(f"\n{name}")
    print(dataset["intent"].value_counts().sort_index())

# 8. Vérifier les proportions
assert len(train_df) + len(validation_df) + len(test_df) == len(df)

print("\nSUCCÈS : séparation terminée !")
print("Fichiers enregistrés dans data/processed/")
