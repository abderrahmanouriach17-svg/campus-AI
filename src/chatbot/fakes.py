"""Composants simulés pour tester le backend avant les vrais modules.

TEMPORAIRE : ces classes respectent le contrat (docs/CONTRACT.md) mais ne
contiennent aucune intelligence. Elles servent uniquement aux tests.
Les données renvoyées sont FICTIVES.
"""

# Intentions PROVISOIRES : à remplacer par celles de configs/intents.json.
_RULES = [
    ("exam_date", "exams", ["examen", "exam", "controle", "contrôle"]),
    ("timetable_day", "timetable", ["emploi du temps", "horaire", "cours demain", "lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi"]),
    ("registration_documents", "registration", ["inscription", "réinscription", "reinscription", "documents", "attestation"]),
    ("course_info", "courses", ["cours", "module", "matière", "matiere", "prof", "enseignant"]),
    ("greeting", "general", ["bonjour", "salut", "hello", "salam"]),
]


class FakePredictor:
    """Simule IntentPredictor.predict(text, top_k=3)."""

    def predict(self, text, top_k=3):
        t = (text or "").lower().strip()
        if t == "test_low_confidence":
            return self._result("course_info", "courses", 0.30, top_k)
        for intent, category, keywords in _RULES:
            if any(k in t for k in keywords):
                return self._result(intent, category, 0.92, top_k)
        return self._result("out_of_scope", "oos", 0.95, top_k, is_oos=True)

    @staticmethod
    def _result(intent, category, confidence, top_k, is_oos=False):
        top = [{"intent": intent, "category": category, "confidence": confidence}]
        return {
            "intent": intent,
            "category": category,
            "confidence": confidence,
            "top_k": top[:top_k],
            "is_oos": is_oos,
        }


def fake_extract_entities(text):
    """Simule extract_entities(text) : renvoie un dict (clés absentes si non trouvées)."""
    t = (text or "").lower()
    entities = {}
    for day in ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi"]:
        if day in t:
            entities["day"] = day
    for course in ["sgbd", "python", "java", "réseaux", "reseaux"]:
        if course in t:
            entities["course"] = course
    return entities


class FakeKnowledgeBase:
    """Simule KnowledgeBase.answer(intent, entities). Données FICTIVES."""

    def answer(self, intent, entities):
        entities = entities or {}
        if intent == "greeting":
            return self._r("found", "Bonjour ! Comment puis-je vous aider ?", [], "fake")
        if intent == "exam_date":
            if "course" not in entities:
                return self._r("missing_info", "Pour quel cours voulez-vous la date d'examen ?", ["course"], None)
            return self._r("found", f"[DONNÉE FICTIVE] Examen de {entities['course']} : date de démonstration.", [], "fake")
        if intent == "timetable_day":
            if "day" not in entities:
                return self._r("missing_info", "Pour quel jour ?", ["day"], None)
            return self._r("found", f"[DONNÉE FICTIVE] Emploi du temps de {entities['day']} : démonstration.", [], "fake")
        if intent in ("course_info", "registration_documents"):
            return self._r("found", "[DONNÉE FICTIVE] Information de démonstration.", [], "fake")
        return self._r("not_found", "Je n'ai pas cette information.", [], None)

    @staticmethod
    def _r(status, text, missing, source):
        return {"status": status, "text": text, "missing": missing, "source": source}