
import pandas as pd
from pathlib import Path

# 1. Chemins des fichiers
ROOT = Path(__file__).resolve().parent

input_file = ROOT / "data" / "raw" / "dataset_raw_v4.csv"
output_file = ROOT / "data" / "raw" / "dataset_raw_v5.csv"

if not input_file.exists():
    raise FileNotFoundError("dataset_raw_v4.csv introuvable.")

df = pd.read_csv(input_file)

print("Dataset initial :", len(df), "questions")

# 2. Nouvelles questions

questions = {
    "goodbye": [
        "Au revoir et à bientôt !",
        "Je vous souhaite une excellente journée.",
        "Merci, je dois vous laisser maintenant.",
        "À la prochaine conversation !",
        "Bonne soirée et à bientôt.",
        "C'était un plaisir de discuter avec vous.",
        "Je termine notre échange ici.",
        "On se retrouve une prochaine fois.",
        "Passez une bonne fin de journée.",
        "Je vous dis à bientôt."
    ],

    "greeting": [
        "Salut, comment allez-vous aujourd'hui ?",
        "Bonjour à toute l'équipe !",
        "Bonsoir, j'espère que vous allez bien.",
        "Coucou, je viens poser une question.",
        "Hello, est-ce que vous êtes disponible ?",
        "Salutations, comment ça se passe ?",
        "Bonjour, je suis nouveau ici.",
        "Bonsoir à vous !",
        "Salut, j'espère que tout va bien.",
        "Hey, bonjour !"
    ],

    "help": [
        "Pouvez-vous m'expliquer comment utiliser ce chatbot ?",
        "J'ai besoin d'un peu d'aide pour commencer.",
        "Quelles sont les fonctionnalités disponibles ?",
        "Comment poser correctement une question ?",
        "Je ne sais pas par où commencer.",
        "Pouvez-vous me guider dans l'utilisation ?",
        "Comment obtenir une réponse à ma demande ?",
        "Quelles questions puis-je vous poser ?",
        "Je rencontre une difficulté, pouvez-vous m'aider ?",
        "Montrez-moi comment fonctionne votre assistant."
    ],

    "thanks": [
        "Merci beaucoup pour votre disponibilité.",
        "C'est très gentil de votre part.",
        "Je vous remercie pour cette explication.",
        "Merci, votre réponse m'a été utile.",
        "Un grand merci pour votre assistance.",
        "Je suis reconnaissant pour votre aide.",
        "Merci infiniment pour les informations.",
        "C'est parfait, merci encore.",
        "Je vous remercie sincèrement.",
        "Merci pour votre patience."
    ],

    "out_of_scope": [
        "Quelle est la recette pour préparer une pizza ?",
        "Quel temps fera-t-il demain à Casablanca ?",
        "Qui a remporté la dernière Coupe du monde ?",
        "Comment dresser un petit chien ?",
        "Quels sont les meilleurs films de cette année ?",
        "Comment organiser un voyage à Paris ?",
        "Quel téléphone portable me conseillez-vous ?",
        "Comment planter des tomates dans un jardin ?",
        "Quelle est la meilleure destination pour les vacances ?",
        "Comment préparer un gâteau au chocolat ?"
    ]
}

# 3. Créer les nouvelles lignes
new_rows = []

for intent, question_list in questions.items():

    category = "oos" if intent == "out_of_scope" else "general"

    for question in question_list:
        new_rows.append({
            "text": question,
            "intent": intent,
            "category": category,
            "source": "synthetic"
        })

new_df = pd.DataFrame(new_rows)

# 4. Vérifications initiales
assert len(df) == 740, (
    f"Erreur : {len(df)} questions trouvées au lieu de 740."
)

assert len(new_df) == 50

# 5. Fusion
result = pd.concat([df, new_df], ignore_index=True)

# 6. Nettoyage et détection des doublons
result["text"] = result["text"].astype(str).str.strip()

normalized = result["text"].str.casefold()

duplicates = result[
    normalized.duplicated(keep=False)
].copy()

missing = result[
    ["text", "intent", "category", "source"]
].isna().sum().sum()

# 7. Vérifier les catégories
expected_categories = {
    "goodbye": "general",
    "greeting": "general",
    "help": "general",
    "thanks": "general",
    "out_of_scope": "oos"
}

conflicts = 0

for intent, category in expected_categories.items():
    conflicts += len(
        result[
            (result["intent"] == intent) &
            (result["category"] != category)
        ]
    )

# 8. Rapport
print("\n========== VALIDATION ==========")

print("Total des questions :", len(result))
print("Intentions :", result["intent"].nunique())
print("Catégories :", result["category"].nunique())
print("Doublons :", len(duplicates))
print("Valeurs manquantes :", missing)
print("Conflits Intent/Category :", conflicts)

print("\n--- Répartition des intentions générales ---")

for intent in questions:
    count = int((result["intent"] == intent).sum())
    print(f"{intent}: {count}")

if len(duplicates) > 0:
    print("\n--- DETAILS DES DOUBLONS ---")
    print(duplicates[["text", "intent", "category"]].to_string(index=False))

# 9. Sauvegarder si tout est correct
if (
    len(result) == 790
    and result["intent"].nunique() == 28
    and result["category"].nunique() == 6
    and len(duplicates) == 0
    and missing == 0
    and conflicts == 0
):
    result.to_csv(
        output_file,
        index=False,
        encoding="utf-8-sig"
    )

    print("\nSUCCÈS : dataset_raw_v5.csv créé !")
    print("Chemin :", output_file)

else:
    print("\nERREUR : vérifiez les données avant de sauvegarder.")
