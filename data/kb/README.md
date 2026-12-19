# Données de la Knowledge Base

Fichiers JSON UTF-8 lus par `src/kb/knowledge_base.py`. Ils sont **vides** : à remplir
uniquement avec des informations officielles. Ce qui est absent donne `not_found`.

Champs communs : `"source"` (origine, ex. nom du document officiel) et `"demo"`
(`true` si les données sont fictives : les réponses sont alors signalées « [DONNÉE FICTIVE] »).

## courses.json
`records` : `{"name", "aliases": [], "teacher", "credits", "content", "resources", "evaluation"}`
(`name` obligatoire, les autres champs optionnels).

## exams.json
`records` : `{"course", "exam_type", "date" (AAAA-MM-JJ), "time", "room", "instructions", "results", "retake", "documents"}`
`exam_type` : `controle_continu`, `examen_final`, `rattrapage`, `partiel`, `devoir_surveille`, `tp`, `oral`, `projet`...

## timetable.json
`records` : `{"group", "day" (lundi...), "start", "end", "course", "room", "teacher"}`
`changes` : liste de textes. `calendar` : liste de textes.

## registration.json
`items` : clés `documents`, `deadline`, `fees`, `procedure`, `reenrollment`, `attestation`
(texte, ou liste de textes).
