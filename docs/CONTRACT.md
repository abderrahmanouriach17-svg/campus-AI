# Contrat d'interfaces entre les modules

Statut : **PROPOSITION v0.2, à valider par toute l'équipe.**
Toute modification passe par Abderrahmane et doit être annoncée au groupe.

## 1. Conventions générales
- Python, encodage **UTF-8** pour tous les fichiers (CSV, JSON, code).
- Chemins avec `pathlib.Path`, jamais de `\` en dur.
- Labels : `configs/intents.json` est la source unique (Ilyas). Une fois validé, il ne change plus sans prévenir Mohamed et Soufiane.
- Intention hors périmètre : `out_of_scope` (catégorie `oos`).
- Confiance : float entre 0 et 1.
- Catégories : `courses`, `exams`, `timetable`, `registration`, `general`, `oos`.

## 2. Dataset (Ilyas -> Mohamed, Soufiane)
Fichiers : `data/raw/`, `data/processed/` (`train.csv`, `val.csv`, `test.csv`).
Colonnes : `text`, `intent`, `category`, `source`.
- `source` indique l'origine (ex. `synthetic`, `manual`, `huggingface:<nom>`).
- Le dataset d'intentions n'est PAS la Knowledge Base.

## 3. NLP (Mohamed -> Soufiane, backend)
- `src/nlp/preprocess.py` : même prétraitement à l'entraînement et à l'inférence.
- `src/nlp/vocab.py` : `PAD=0`, `UNK=1`, vocabulaire construit **uniquement sur train**. Méthodes : `build`, `encode`, `save`, `load`.
- `src/nlp/dataset.py` : `IntentDataset` et DataLoaders PyTorch.

## 4. Prédicteur (Soufiane -> backend)
```python
from src.model.predict import IntentPredictor
predictor = IntentPredictor(models_dir="models")
result = predictor.predict(text, top_k=3)
```
Retour (dict) :
```python
{
  "intent": str,
  "category": str,
  "confidence": float,
  "top_k": [{"intent": str, "category": str, "confidence": float}, ...],
  "is_oos": bool
}
```
Artefacts attendus dans `models/` : poids, vocabulaire, mapping des labels, configuration, seuil de confiance, métriques. Chargement possible sur **CPU**.

## 5. Extraction d'entités (Salah -> backend)
```python
from src.kb.entities import extract_entities
entities = extract_entities(text)
```
Retour : dict. Clés possibles (absentes si non trouvées) :
`course`, `day`, `date`, `group`, `exam_type`.
Si rien n'est trouvé : dict vide `{}` (jamais `None`).

## 6. Knowledge Base (Salah -> backend)
```python
from src.kb.knowledge_base import KnowledgeBase
kb = KnowledgeBase(data_dir="data/kb")
res = kb.answer(intent, entities)
```
Retour (dict) :
```python
{
  "status": str,         # found | missing_info | not_found | ambiguous
  "text": str,           # réponse ou message clair
  "missing": list[str],  # précisions demandées (ex. ["course"])
  "source": str | None   # origine de l'information
}
```
Règles :
- Aucune date, salle, note, procédure ou frais inventés.
- Les données fictives de démonstration sont signalées comme telles.
- `missing_info` : il manque une entité ; `missing` la liste et `text` pose la question.
- `not_found` : l'information n'existe pas dans la base ; `text` le dit clairement.

## 7. Moteur du chatbot (Abderrahmane -> interface)
```python
from src.chatbot.engine import ChatbotEngine
engine = ChatbotEngine(predictor, extract_entities, kb)
session = engine.new_session()
out = engine.respond(message, session)
```
Paramètres optionnels du constructeur : `confidence_threshold` (défaut 0.5, filet de sécurité du moteur ; le seuil officiel est défini par Soufiane sur la validation) et `max_history` (défaut 20).

Retour de `respond` (dict) :
```python
{
  "text": str,
  "intent": str | None,
  "category": str | None,
  "confidence": float,
  "status": str,
  "top_k": list
}
```

Valeurs possibles de `status` :

| Statut | Signification | Affichage conseillé (interface) |
|---|---|---|
| `ok` | Information trouvée (le `found` de la KB devient `ok`) | Afficher `text` |
| `missing_info` | Il manque une précision (cours, jour...) | Afficher `text` (question de précision) |
| `not_found` | Information absente de la base | Afficher `text` |
| `ambiguous` | Question ambiguë | Afficher `text` |
| `low_confidence` | Confiance du modèle trop faible | Afficher `text` + invitation à reformuler |
| `out_of_scope` | Question hors périmètre | Afficher `text` |
| `empty_message` | Message vide | Afficher `text` |
| `error` | Erreur interne (loguée côté moteur) | Afficher `text` |

Règles :
- L'interface affiche toujours `text` quel que soit le statut.
- `intent` et `category` peuvent valoir `None` (message vide ou erreur).

### Session
`session` est un dict créé par `engine.new_session()` et conservé par l'interface (un par utilisateur, ex. `st.session_state`) :
```python
{
  "history": [{"user": str, "bot": str, "intent": str | None, "status": str}, ...],
  "last_intent": str | None,
  "last_entities": dict,
  "pending": dict | None   # question en attente d'une précision
}
```
- L'historique est limité aux `max_history` derniers échanges.
- **Précision en attente** : après un `missing_info`, si l'étudiant répond avec une entité (ex. « SGBD »), le moteur complète la question précédente au lieu de relancer le modèle.

## 8. Composants simulés (tests uniquement)
`src/chatbot/fakes.py` contient `FakePredictor`, `fake_extract_entities` et `FakeKnowledgeBase`.
- Ils respectent ce contrat mais ne contiennent aucune intelligence.
- Leurs données sont **fictives** et leurs intentions **provisoires**.
- Ils servent uniquement aux tests du backend et seront retirés du pipeline réel avant la démonstration.

## 9. Workflow Git
- Branches : `main` (stable) <- `develop` <- `feature/<nom>`.
- Après une tâche testée : `git add`, `git commit`, `git push`, puis Pull Request vers `develop`.
- Abderrahmane relit et fusionne. Personne ne pousse directement sur `main`.
- Branches de l'équipe : `feature/backend`, `feature/dataset`, `feature/nlp`, `feature/bilstm`, `feature/kb-ui`.

## 10. Règles anti-fuite
- Vocabulaire et augmentation : **train uniquement**.
- Seuil de confiance réglé sur **validation**, jamais sur test.
- Métriques annoncées uniquement après exécution réelle.