# Documentation du Dataset

## 1. Présentation

Le dataset est destiné à entraîner et à évaluer un chatbot intelligent d’assistance aux étudiants.

Il contient des questions formulées en langage naturel et associées à des intentions et des catégories afin de permettre au modèle de comprendre les demandes des étudiants.

Le dataset final contient **790 questions**, réparties sur **28 intentions** et **6 catégories**.

## 2. Structure des données

Le dataset contient quatre colonnes :

- `text` : question formulée par l'étudiant.
- `intent` : intention associée à la question.
- `category` : domaine fonctionnel de la question.
- `source` : origine de la question.

## 3. Organisation des intentions

Le dataset contient 28 intentions réparties sur 6 catégories :

- **Courses** : 6 intentions.
- **Exams** : 6 intentions.
- **Timetable** : 5 intentions.
- **Registration** : 6 intentions.
- **General** : 4 intentions.
- **OOS** : 1 intention.

La répartition des exemples est équilibrée : 30 questions pour la majorité des intentions et 20 questions pour les intentions générales et OOS.

## 4. Sources des données

Les questions utilisées sont des exemples synthétiques créés pour représenter différentes formulations possibles des demandes étudiantes.

Elles sont identifiées par la valeur `synthetic` dans la colonne `source`.

Aucune information universitaire réelle n'est inventée ou présentée comme une donnée officielle.

## 5. Nettoyage et validation

Les opérations réalisées comprennent :

- Vérification des valeurs manquantes.
- Détection des doublons exacts.
- Détection des quasi-doublons à l'aide de la similarité textuelle.
- Vérification de la cohérence des intentions et des catégories.
- Contrôle des exemples ambigus.
- Vérification des chevauchements entre les ensembles Train, Validation et Test.

### Résultats de validation

- Valeurs manquantes : 0.
- Erreurs détectées : 0.
- Avertissements : 0.
- Doublons exacts entre les ensembles : 0.
- Quasi-doublons détectés entre les ensembles : 0.
- Chevauchements entre les ensembles : 0.

La validation du dataset s'est terminée sans erreur ni avertissement.

## 6. Répartition des données

Le dataset final contient 790 questions réparties en trois ensembles :

| Ensemble | Nombre de questions | Pourcentage |
|---|---:|---:|
| Train | 553 | 70 % |
| Validation | 118 | 15 % |
| Test | 119 | 15 % |
| **Total** | **790** | **100 %** |

Les trois ensembles sont séparés afin de limiter les fuites de données (*Data Leakage*) pendant l'entraînement et l'évaluation du modèle.

## 7. Analyse exploratoire (EDA)

L'analyse exploratoire des données a permis d'étudier :

- La distribution des intentions.
- La répartition des catégories.
- Le nombre d'exemples par intention.
- Les caractéristiques générales des questions.
- La longueur des textes.

### Statistiques générales

- Nombre de questions : 790.
- Nombre d'intentions : 28.
- Nombre de catégories : 6.
- Longueur minimale : 6 caractères.
- Longueur maximale : 77 caractères.
- Longueur moyenne : 49,74 caractères.

Les résultats de l'analyse sont disponibles dans le dossier `reports/` ainsi que dans le notebook `notebooks/eda_dataset.ipynb`.

## 8. Fichiers livrés

Les fichiers liés à la préparation et à la validation du dataset sont organisés comme suit :

- `configs/intents.json`
- `data/raw/dataset_raw_v5.csv`
- `data/processed/train.csv`
- `data/processed/val.csv`
- `data/processed/test.csv`
- `src/data/validate_dataset.py`
- `src/data/eda_dataset.py`
- `src/data/check_similarity.py`
- `split_dataset.py`
- `verify_split.py`
- `reports/eda_report.txt`
- `reports/category_distribution.png`
- `reports/intent_distribution.png`
- `notebooks/eda_dataset.ipynb`

## 9. Conclusion

Le dataset final est préparé, nettoyé, analysé et validé.

Il contient 790 questions réparties sur 28 intentions et 6 catégories. La séparation en ensembles Train, Validation et Test a été effectuée avec succès.

Les vérifications réalisées n'ont détecté aucune erreur, aucun avertissement et aucun quasi-doublon entre les trois ensembles.

Le dataset est ainsi prêt à être utilisé dans le pipeline NLP pour la préparation des données et l'entraînement du modèle de classification BiLSTM.