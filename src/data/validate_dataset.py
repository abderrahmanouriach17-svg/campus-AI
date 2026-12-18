
import csv
import json
from pathlib import Path
from collections import Counter

# Racine du projet
ROOT = Path(__file__).resolve().parents[2]

DATASET_PATH = ROOT / "data" / "raw" / "dataset_raw_v5.csv"
INTENTS_PATH = ROOT / "configs" / "intents.json"

REQUIRED_COLUMNS = ["text", "intent", "category", "source"]


def main():
    # Vérifier les fichiers
    if not DATASET_PATH.exists():
        print("ERREUR : Dataset introuvable.")
        return

    if not INTENTS_PATH.exists():
        print("ERREUR : intents.json introuvable.")
        return

    # Charger les intentions
    with open(INTENTS_PATH, "r", encoding="utf-8") as file:
        config = json.load(file)

    categories = set(config["categories"])
    intent_mapping = {
        item["name"]: item["category"]
        for item in config["intents"]
    }

    # Charger le dataset
    with open(DATASET_PATH, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames

        if columns != REQUIRED_COLUMNS:
            print("ERREUR : Colonnes incorrectes.")
            print("Colonnes trouvées :", columns)
            print("Colonnes attendues :", REQUIRED_COLUMNS)
            return

        rows = list(reader)

    errors = []
    warnings = []

    # Vérification des données
    for index, row in enumerate(rows, start=2):
        text = row["text"].strip()
        intent = row["intent"].strip()
        category = row["category"].strip()
        source = row["source"].strip()

        if not text:
            errors.append(f"Ligne {index} : texte vide.")

        if not intent:
            errors.append(f"Ligne {index} : intent vide.")
        elif intent not in intent_mapping:
            errors.append(f"Ligne {index} : intent inconnu ({intent}).")

        if not category:
            errors.append(f"Ligne {index} : category vide.")
        elif category not in categories:
            errors.append(f"Ligne {index} : catégorie inconnue ({category}).")

        if intent in intent_mapping and category != intent_mapping[intent]:
            errors.append(
                f"Ligne {index} : catégorie incorrecte pour {intent}."
            )

        if not source:
            errors.append(f"Ligne {index} : source vide.")

    # Détection des doublons
    texts = [row["text"].strip().casefold() for row in rows]
    duplicates = [
        text for text, count in Counter(texts).items()
        if text and count > 1
    ]

    if duplicates:
        warnings.append(
            f"{len(duplicates)} texte(s) dupliqué(s) détecté(s)."
        )

    # Statistiques
    intent_counts = Counter(row["intent"] for row in rows)
    category_counts = Counter(row["category"] for row in rows)

    lengths = [
        len(row["text"].strip())
        for row in rows
        if row["text"].strip()
    ]

    print("\n========== RAPPORT DE VALIDATION ==========")
    print("Nombre total de lignes :", len(rows))
    print("Nombre d'intentions :", len(intent_mapping))
    print("Nombre de catégories :", len(categories))

    print("\n--- Répartition par intention ---")
    for intent in sorted(intent_mapping):
        print(f"{intent}: {intent_counts[intent]}")

        if intent_counts[intent] < 20:
            warnings.append(
                f"{intent} : seulement {intent_counts[intent]} exemples."
            )

    print("\n--- Répartition par catégorie ---")
    for category, count in sorted(category_counts.items()):
        print(f"{category}: {count}")

    if lengths:
        print("\n--- Longueur des textes ---")
        print("Minimum :", min(lengths))
        print("Maximum :", max(lengths))
        print("Moyenne :", round(sum(lengths) / len(lengths), 2))

    print("\n--- Résultats ---")
    print("Nombre d'erreurs :", len(errors))
    print("Nombre d'avertissements :", len(warnings))

    for error in errors:
        print("ERREUR :", error)

    for warning in warnings:
        print("AVERTISSEMENT :", warning)

    if not errors:
        print("\nValidation terminée : aucune erreur détectée.")
    else:
        print("\nValidation échouée : corriger les erreurs.")

    print("===========================================\n")


if __name__ == "__main__":
    main()
