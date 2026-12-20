# Chatbot intelligent d'assistance aux étudiants

Mini-projet *Intelligence Artificielle Avancée* (IDD S3, EST Tétouan, Dr. Chaimae Ouazri).

Le chatbot répond aux questions des étudiants sur quatre domaines : **cours**, **examens**, **emploi du temps** et **inscriptions**. Il ne répond qu'à partir des informations présentes dans sa base de connaissances et dit clairement quand une information est absente.

* Application en ligne : **https://chatbot-etudiant-ia-9a9pxiuvkatc77cy5r2uum.streamlit.app/**
* Dépôt GitHub : https://github.com/abderrahmanouriach17-svg/chatbot-etudiant-ia

## Pipeline

```
Question -> prétraitement NLP -> classification BiLSTM -> extraction d'entités
         -> Knowledge Base -> réponse (interface Streamlit)
```

|Étape|Rôle|Fichier|
|-|-|-|
|Prétraitement|minuscules, sans accents ni ponctuation, tokenisation|`src/nlp/preprocess.py`|
|Vocabulaire|PAD=0, UNK=1, construit sur le train uniquement|`src/nlp/vocab.py`|
|Données PyTorch|`IntentDataset`, DataLoaders avec padding|`src/nlp/dataset.py`|
|Modèle|Embedding, BiLSTM, pooling max + moyenne, Linear|`src/model/bilstm.py`|
|Prédiction|intention, catégorie, confiance, top-k|`src/model/predict.py`|
|Entités|cours, jour, date, groupe, type d'examen|`src/kb/entities.py`|
|Base de connaissances|réponse structurée (statut, texte, source)|`src/kb/knowledge\_base.py`|
|Moteur|orchestration, sessions, cas d'erreur|`src/chatbot/engine.py`|
|Interface|application Streamlit|`app/streamlit\_app.py`|

## Équipe

|Membre|Rôle|
|-|-|
|Abderrahmane Ouriach|Chef de projet, backend, intégration, déploiement|
|Ilyas Lamkadmi|Dataset|
|Mohamed Abrrane|NLP|
|Soufiane Boufkran|Deep Learning (BiLSTM)|
|Salah Eddin Hader|Knowledge Base, entités, interface|

## Installation (Windows)

```
git clone https://github.com/abderrahmanouriach17-svg/chatbot-etudiant-ia.git
cd chatbot-etudiant-ia
python -m venv .venv
.venv\\Scripts\\activate.bat
pip install -r requirements.txt
```

## Lancement

```
set CHATBOT\_MODE=real
streamlit run app/streamlit\_app.py
```

`CHATBOT\_MODE=fake` lance une version de démonstration avec des composants simulés (sans modèle).

## Tests

```
python -m pytest -q tests
```

## Entraîner et évaluer le modèle

```
python -m src.nlp.dataset              # crée models/vocab.json et models/labels.json
python -m src.model.baseline\_tfidf     # référence TF-IDF + régression logistique
python -m src.model.train              # entraîne le BiLSTM (validation uniquement)
python -m src.model.evaluate --split val
python -m src.model.evaluate --split test   # évaluation finale, une seule fois
```

Le notebook Google Colab `notebooks/train\_bilstm\_colab.ipynb` reproduit ces étapes.

## Données

* `data/raw/` : dataset brut. `data/processed/` : `train.csv`, `val.csv`, `test.csv` (colonnes `text`, `intent`, `category`, `source`).
* 28 intentions (liste dans `configs/intents.json`), questions en français, **synthétiques** (colonne `source`).
* Séparation : 553 questions en train, 118 en validation, 119 en test.
* Le dataset d'intentions est distinct de la base de connaissances (`data/kb/`). **Les données de la base de connaissances sont fictives, à des fins de démonstration.**
* Détails : `docs/DATASET.md` et `reports/eda\_report.txt`.

## Résultats

Modèle : BiLSTM (embedding 100, état caché 128, dropout 0,5, learning rate 0,002, weight decay 1e-4), meilleure époque choisie sur la validation. Métriques calculées par `python -m src.model.evaluate`.

|Jeu|Modèle|Accuracy|Macro-F1|
|-|-|-|-|
|Validation (118)|BiLSTM|0,7458|0,736|
|Validation (118)|TF-IDF + régression logistique|0,7458|0,7496|
|Test (119)|BiLSTM|0,7311|0,714|
|Test (119)|TF-IDF + régression logistique|0,7227|0,7202|

Les deux modèles obtiennent des performances comparables. Le jeu de test n'a été évalué qu'une fois, après avoir figé le modèle.

## Limites

* Dataset petit (environ 20 exemples par intention) et synthétique, uniquement en français.
* Les intentions `help` et `out\_of\_scope` ont peu d'exemples : certaines questions hors périmètre peuvent atteindre la base de connaissances.
* La base de connaissances contient des données fictives de démonstration.

## Documentation

* `docs/CONTRACT.md` : interfaces entre les modules
* `docs/NLP.md` : pipeline NLP
* `docs/DATASET.md` : construction du dataset

