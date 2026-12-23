"""Moteur central du chatbot : orchestre Predictor -> entités -> Knowledge Base.

Contrat (docs/CONTRACT.md) :
    respond(message, session) -> dict(text, intent, category, confidence, status, top_k)
"""
import logging

from src.chatbot.assistant import understand

from src.chatbot.smalltalk import smalltalk

logger = logging.getLogger(__name__)

MSG_EMPTY = "Veuillez écrire votre question."
MSG_OOS = (
    "Bonne question, mais elle sort de mon domaine. Je peux vous aider sur "
    "les cours, les examens, "
    "l'emploi du temps et les inscriptions."
)
MSG_LOW_CONF = (
    "Je ne suis pas sûr d'avoir compris votre question. "
    "Pouvez-vous la reformuler (cours, examens, emploi du temps ou inscriptions) ?"
)
MSG_ERROR = "Une erreur est survenue. Veuillez réessayer."

# Le statut "found" de la Knowledge Base devient "ok" côté moteur.
_KB_STATUS_MAP = {"found": "ok"}


class ChatbotEngine:
    def __init__(self, predictor, entity_extractor, knowledge_base,
                 confidence_threshold=0.5, max_history=20):
        """
        predictor         : objet avec predict(text, top_k=3)
        entity_extractor  : fonction extract_entities(text) -> dict
        knowledge_base    : objet avec answer(intent, entities)
        confidence_threshold : filet de sécurité du moteur (le seuil officiel
                               est défini par Soufiane sur la validation)
        """
        self.predictor = predictor
        self.entity_extractor = entity_extractor
        self.kb = knowledge_base
        self.confidence_threshold = confidence_threshold
        self.max_history = max_history

    @staticmethod
    def new_session():
        return {
            "history": [],
            "last_intent": None,
            "last_entities": {},
            "pending": None,  # question en attente d'une précision
        }

    def respond(self, message, session=None):
        if session is None:
            session = self.new_session()
        text = (message or "").strip()

        if not text:
            result = self._result(MSG_EMPTY, None, None, 0.0, "empty_message", [])
            return self._finish(session, text, result)

        try:
            result = self._process(text, session)
        except Exception:
            logger.exception("Erreur dans le moteur du chatbot")
            session["pending"] = None
            result = self._result(MSG_ERROR, None, None, 0.0, "error", [])
        return self._finish(session, text, result)

    # ------------------------------------------------------------------
    def _process(self, text, session):
        entities = self.entity_extractor(text) or {}
        pending = session.get("pending")

        # Cas 1 : l'étudiant répond à une demande de précision
        if pending and entities:
            merged = {**pending["entities"], **entities}
            kb_res = self.kb.answer(pending["intent"], merged)
            return self._from_kb(kb_res, pending["intent"], pending["category"],
                                 pending["confidence"], [], merged, session)

        # Cas 2 : nouvelle question
        session["pending"] = None
        pred = self.predictor.predict(text, top_k=3)
        intent = pred.get("intent")
        category = pred.get("category")
        confidence = float(pred.get("confidence", 0.0))
        top_k = pred.get("top_k", [])

        guided = understand(text, pending, self.kb)
        if guided:
            session["pending"] = guided["pending"]
            result = self._result(guided["text"], guided["intent"], guided["category"],
                                  1.0, "ok", top_k)
            result["suggestions"] = guided["suggestions"]
            return result

        small = smalltalk(text)
        if small:
            return self._result(small[1], small[0], "general", 1.0, "ok", top_k)

        if pred.get("is_oos"):
            return self._result(MSG_OOS, intent, category, confidence, "out_of_scope", top_k)
        if confidence < self.confidence_threshold:
            return self._result(MSG_LOW_CONF, intent, category, confidence, "low_confidence", top_k)

        kb_res = self.kb.answer(intent, entities)
        return self._from_kb(kb_res, intent, category, confidence, top_k, entities, session)

    def _from_kb(self, kb_res, intent, category, confidence, top_k, entities, session):
        kb_status = kb_res.get("status", "not_found")
        status = _KB_STATUS_MAP.get(kb_status, kb_status)
        if status == "missing_info":
            session["pending"] = {
                "intent": intent, "category": category,
                "confidence": confidence, "entities": entities,
            }
        else:
            session["pending"] = None
        session["last_intent"] = intent
        session["last_entities"] = entities
        return self._result(kb_res.get("text", ""), intent, category, confidence, status, top_k)

    @staticmethod
    def _result(text, intent, category, confidence, status, top_k):
        return {
            "text": text,
            "intent": intent,
            "category": category,
            "confidence": confidence,
            "status": status,
            "top_k": top_k,
        }

    def _finish(self, session, user_text, result):
        session["history"].append({
            "user": user_text,
            "bot": result["text"],
            "intent": result["intent"],
            "status": result["status"],
        })
        session["history"] = session["history"][-self.max_history:]
        return result