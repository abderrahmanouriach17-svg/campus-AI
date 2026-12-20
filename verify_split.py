
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data" / "processed"

files = {
    "train": DATA_DIR / "train.csv",
    "val": DATA_DIR / "val.csv",
    "test": DATA_DIR / "test.csv"
}

expected_columns = ["text", "intent", "category", "source"]
expected_sizes = {"train": 553, "val": 118, "test": 119}

datasets = {}

for name, path in files.items():
    df = pd.read_csv(path, encoding="utf-8-sig")

    assert list(df.columns) == expected_columns, (
        f"Colonnes incorrectes : {name}"
    )
    assert len(df) == expected_sizes[name], (
        f"Nombre de lignes incorrect : {name}"
    )
    assert not df.isnull().any().any(), (
        f"Valeurs manquantes : {name}"
    )

    datasets[name] = df

# Vérifier les intentions et catégories
all_data = pd.concat(datasets.values(), ignore_index=True)

assert len(all_data) == 790
assert all_data["intent"].nunique() == 28
assert all_data["category"].nunique() == 6

# Vérifier les chevauchements entre les fichiers
texts = {
    name: set(df["text"].str.strip().str.casefold())
    for name, df in datasets.items()
}

assert not texts["train"] & texts["val"], "Train / Val overlap"
assert not texts["train"] & texts["test"], "Train / Test overlap"
assert not texts["val"] & texts["test"], "Val / Test overlap"

print("\n========== VERIFICATION FINALE ==========")
print("Train :", len(datasets["train"]))
print("Validation :", len(datasets["val"]))
print("Test :", len(datasets["test"]))
print("Total :", len(all_data))
print("Intentions :", all_data["intent"].nunique())
print("Catégories :", all_data["category"].nunique())
print("Valeurs manquantes : 0")
print("Chevauchements : 0")
print("\nSUCCES : Dataset prêt pour livraison !")
