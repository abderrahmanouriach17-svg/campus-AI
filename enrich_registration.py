
import pandas as pd
from pathlib import Path

# 1. Charger le dataset précédent
input_file = Path("data/raw/dataset_raw_v3.csv")
output_file = Path("data/raw/dataset_raw_v4.csv")

if not input_file.exists():
    raise FileNotFoundError(
        "Fichier dataset_raw_v3.csv introuvable dans data/raw/"
    )

df = pd.read_csv(input_file)

print("Dataset initial :", len(df), "questions")

# 2. Nouvelles questions REGISTRATION

questions = {
    "registration_documents": [
        "Quels documents dois-je fournir pour m'inscrire à l'EST ?",
        "La copie de la carte nationale est-elle obligatoire ?",
        "Faut-il déposer les originaux des diplômes ?",
        "Quels papiers sont demandés dans le dossier ?",
        "Dois-je joindre des photos d'identité ?",
        "Un extrait d'acte de naissance est-il nécessaire ?",
        "Comment savoir si mon dossier est complet ?",
        "Faut-il fournir une attestation de réussite ?",
        "Dois-je ajouter mes relevés de notes ?",
        "Combien de copies de la carte nationale faut-il ?",
        "Les documents doivent-ils être légalisés ?",
        "Puis-je déposer une copie provisoire du diplôme ?",
        "Une photo récente est-elle exigée ?",
        "Quels justificatifs apporter le jour du dépôt ?",
        "Le dossier contient-il un formulaire à remplir ?",
        "Dois-je fournir une enveloppe avec mes documents ?",
        "Le relevé du baccalauréat est-il obligatoire ?",
        "Peut-on déposer un dossier incomplet ?",
        "Où trouver la liste des documents nécessaires ?",
        "Quels documents supplémentaires sont demandés aux étudiants étrangers ?"
    ],

    "registration_deadline": [
        "Quelle est la date limite pour déposer le dossier ?",
        "Jusqu'à quand peut-on finaliser l'inscription ?",
        "À quelle date les inscriptions administratives seront-elles clôturées ?",
        "La date limite d'inscription a-t-elle été annoncée ?",
        "Peut-on déposer le dossier après la date officielle ?",
        "Quelle est la dernière journée pour s'inscrire ?",
        "Quand commencent les inscriptions administratives ?",
        "Quand faut-il remettre les documents ?",
        "Le délai d'inscription a-t-il été prolongé ?",
        "Comment connaître la date limite de réinscription ?",
        "Les inscriptions restent-elles ouvertes toute la semaine ?",
        "Quand ferme la plateforme d'inscription ?",
        "Existe-t-il un délai spécial pour les nouveaux étudiants ?",
        "Quel est le délai pour compléter un dossier incomplet ?",
        "Peut-on demander un délai supplémentaire ?",
        "Quand les inscriptions des retardataires seront-elles fermées ?",
        "Quand faut-il terminer la procédure d'inscription ?",
        "La date limite dépend-elle de la filière ?",
        "Y a-t-il une date différente pour le dépôt physique ?",
        "Où consulter le calendrier officiel des inscriptions ?"
    ],

    "registration_fees": [
        "Quels sont les frais à payer lors de l'inscription ?",
        "L'inscription à l'EST est-elle payante ?",
        "Quel montant faut-il régler pour finaliser l'inscription ?",
        "Y a-t-il des frais de dossier ?",
        "Comment payer les frais d'inscription ?",
        "Le paiement se fait-il en ligne ou à l'établissement ?",
        "Un reçu est-il délivré après le paiement ?",
        "Quels sont les frais de réinscription ?",
        "Dois-je payer des frais supplémentaires ?",
        "Les frais sont-ils identiques pour toutes les filières ?",
        "Peut-on payer les frais en plusieurs fois ?",
        "Quel justificatif présenter après le paiement ?",
        "Les frais sont-ils remboursables en cas de désistement ?",
        "Le paiement par carte bancaire est-il accepté ?",
        "À quel service dois-je m'adresser pour payer ?",
        "Existe-t-il une exonération des frais ?",
        "Comment vérifier que mon paiement est enregistré ?",
        "Faut-il payer avant de déposer le dossier ?",
        "Les frais changent-ils chaque année ?",
        "Où trouver les informations sur les frais d'inscription ?"
    ],

    "registration_procedure": [
        "Quelles sont les étapes pour une première inscription ?",
        "Comment procéder pour s'inscrire administrativement ?",
        "L'inscription se fait-elle d'abord en ligne ?",
        "Quelle est l'étape après la préinscription ?",
        "Où déposer mon dossier d'inscription ?",
        "Faut-il prendre un rendez-vous avant le dépôt ?",
        "Comment valider définitivement mon inscription ?",
        "Dois-je créer un compte sur la plateforme ?",
        "Que faire après avoir rempli le formulaire ?",
        "Comment obtenir la confirmation de mon inscription ?",
        "Peut-on envoyer le dossier par courrier ?",
        "Quel service s'occupe des inscriptions ?",
        "Comment savoir si mon inscription est acceptée ?",
        "Dois-je me présenter personnellement ?",
        "Que faire en cas de problème sur la plateforme ?",
        "Comment corriger une erreur dans le formulaire ?",
        "Quand reçoit-on le reçu de dépôt du dossier ?",
        "Le dépôt du dossier suffit-il pour être inscrit ?",
        "Comment finaliser l'inscription après l'admission ?",
        "Existe-t-il un guide de la procédure d'inscription ?"
    ],

    "registration_reenrollment": [
        "Comment effectuer la réinscription pour l'année prochaine ?",
        "Quels documents préparer pour se réinscrire ?",
        "Quand commence la réinscription des anciens étudiants ?",
        "La réinscription se fait-elle sur la même plateforme ?",
        "Dois-je déposer un nouveau dossier ?",
        "Quelles sont les étapes de la réinscription ?",
        "Les étudiants qui passent en année supérieure doivent-ils se réinscrire ?",
        "Comment obtenir le formulaire de réinscription ?",
        "La carte d'étudiant doit-elle être renouvelée chaque année ?",
        "Peut-on se réinscrire avec des modules en dette ?",
        "Le reçu de l'année précédente est-il nécessaire ?",
        "Comment vérifier que ma réinscription est validée ?",
        "Y a-t-il des frais de réinscription ?",
        "Que faire si la plateforme refuse ma réinscription ?",
        "La réinscription nécessite-t-elle une présence physique ?",
        "Quelle est la procédure pour redoubler ?",
        "Puis-je modifier mes informations pendant la réinscription ?",
        "Les étudiants en rattrapage doivent-ils se réinscrire ?",
        "À qui demander de l'aide pour la réinscription ?",
        "Où consulter les consignes de réinscription ?"
    ],

    "registration_attestation": [
        "Quelle démarche suivre pour recevoir mon certificat de scolarité ?",        "À quel service demander une attestation d'inscription ?",
        "Quels documents présenter pour récupérer une attestation ?",
        "Combien de temps faut-il pour recevoir une attestation ?",
        "Puis-je demander une attestation après le dépôt du dossier ?",
        "Comment faire une demande d'attestation de présence ?",
        "Peut-on récupérer l'attestation le jour même ?",
        "L'attestation peut-elle être envoyée par e-mail ?",
        "Faut-il présenter la carte étudiant ?",
        "Comment obtenir un duplicata de mon attestation ?",
        "Une demande écrite est-elle nécessaire ?",
        "À qui s'adresser si mon attestation n'est pas prête ?",
        "Peut-on obtenir une attestation provisoire ?",
        "Quelle est la procédure pour retirer une attestation ?",
        "Quelqu'un peut-il récupérer mon attestation à ma place ?",
        "Faut-il payer pour obtenir une attestation ?",
        "Comment demander une attestation pour une bourse ?",
        "L'attestation indique-t-elle ma filière et mon année ?",
        "Que faire si les informations de mon attestation sont incorrectes ?",
        "Où se trouve le bureau des attestations ?"
    ]
}

# 3. Créer les nouvelles lignes
new_rows = []

for intent, questions_list in questions.items():
    for question in questions_list:
        new_rows.append({
            "text": question,
            "intent": intent,
            "category": "registration",
            "source": "synthetic"
        })

new_df = pd.DataFrame(new_rows)

# 4. Vérifier les anciennes catégories et intentions
assert len(df) == 620, (
    f"Erreur : le dataset contient {len(df)} lignes au lieu de 620."
)

assert len(new_df) == 120

# 5. Fusionner les datasets
result = pd.concat([df, new_df], ignore_index=True)

# Identifier les questions dupliquees
result["text_normalized"] = (
    result["text"].astype(str).str.strip().str.casefold()
)

duplicates_details = result[
    result["text_normalized"].duplicated(keep=False)
].sort_values("text_normalized")

print("\n========== DETAILS DES DOUBLONS ==========")

if len(duplicates_details) > 0:
    print(
        duplicates_details[
            ["text", "intent", "category", "source"]
        ].to_string(index=False)
    )
else:
    print("Aucun doublon detecte.")

result.drop(columns=["text_normalized"], inplace=True)


# 6. Contrôle qualité
result["text"] = result["text"].astype(str).str.strip()

duplicates = result["text"].str.casefold().duplicated().sum()
missing = result[["text", "intent", "category", "source"]].isna().sum().sum()
conflicts = (
    result.groupby("intent")["category"].nunique() > 1
).sum()

print("\n========== VALIDATION ==========")
print("Total des questions :", len(result))
print("Intentions :", result["intent"].nunique())
print("Catégories :", result["category"].nunique())
print("Doublons :", duplicates)
print("Valeurs manquantes :", missing)
print("Conflits Intent/Category :", conflicts)

print("\n--- REGISTRATION ---")
print(
    result[result["category"] == "registration"]
    ["intent"].value_counts().sort_index()
)
print("\n--- DIAGNOSTIC ---")
print("Doublons :", duplicates)
print("Valeurs manquantes :", missing)
print("Conflits :", conflicts)
# 7. Enregistrer uniquement si tout est correct
if duplicates == 0 and missing == 0 and conflicts == 0:
    result.to_csv(output_file, index=False, encoding="utf-8-sig")
    print("\nSUCCÈS : dataset_raw_v4.csv créé !")
    print("Chemin :", output_file)
else:
    print("\nERREUR : vérifie les données avant de sauvegarder.")
