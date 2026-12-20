
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

DATASET_PATH = ROOT / "data" / "raw" / "dataset_raw_v5.csv"
REPORT_PATH = ROOT / "reports" / "eda_report.txt"

# Charger le dataset
df = pd.read_csv(DATASET_PATH)

# Créer le dossier reports s'il n'existe pas
REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

# Statistiques générales
print("\n===== ANALYSE DU DATASET =====")
print("Nombre de questions :", len(df))
print("Nombre d'intentions :", df["intent"].nunique())
print("Nombre de catégories :", df["category"].nunique())

# Répartition par intention
intent_counts = df["intent"].value_counts().sort_index()

print("\n===== EXEMPLES PAR INTENTION =====")
print(intent_counts)

# Répartition par catégorie
category_counts = df["category"].value_counts()

print("\n===== EXEMPLES PAR CATÉGORIE =====")
print(category_counts)

# Longueur des questions
df["text_length"] = df["text"].astype(str).str.len()

print("\n===== LONGUEUR DES QUESTIONS =====")
print("Minimum :", df["text_length"].min())
print("Maximum :", df["text_length"].max())
print("Moyenne :", round(df["text_length"].mean(), 2))

# Graphique des intentions
plt.figure(figsize=(12, 7))
intent_counts.plot(kind="bar")
plt.title("Nombre d'exemples par intention")
plt.xlabel("Intentions")
plt.ylabel("Nombre d'exemples")
plt.xticks(rotation=70)
plt.tight_layout()
plt.savefig(ROOT / "reports" / "intent_distribution.png")
plt.close()

# Graphique des catégories
plt.figure(figsize=(9, 5))
category_counts.plot(kind="bar")
plt.title("Nombre d'exemples par catégorie")
plt.xlabel("Catégories")
plt.ylabel("Nombre d'exemples")
plt.tight_layout()
plt.savefig(ROOT / "reports" / "category_distribution.png")
plt.close()

# Rapport texte
with open(REPORT_PATH, "w", encoding="utf-8") as file:
    file.write("RAPPORT EDA DU DATASET\n\n")
    file.write(f"Nombre de questions : {len(df)}\n")
    file.write(f"Nombre d'intentions : {df['intent'].nunique()}\n")
    file.write(f"Nombre de catégories : {df['category'].nunique()}\n\n")
    file.write("Répartition par intention :\n")
    file.write(intent_counts.to_string())
    file.write("\n\nRépartition par catégorie :\n")
    file.write(category_counts.to_string())
    file.write("\n\nStatistiques de longueur :\n")
    file.write(df["text_length"].describe().to_string())

print("\nEDA terminée avec succès !")
print("Rapport enregistré dans :", REPORT_PATH)
print("Graphiques enregistrés dans reports/")
