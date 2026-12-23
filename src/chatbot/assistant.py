"""Comprend les demandes courtes et guide l'étudiant."""
from src.nlp.preprocess import normalize

# mots sans importance pour reconnaître le sujet demandé
FILLER = set("""a afficher avoir can connaitre d de des donne donner donnez du est give i
je l la le les liste list me mes moi montre montrer montrez mon my of please plait pouvez
quels quelles s show sont stp svp tell the to tous toutes veux voir voudrais vous want
all est ce que""".split())

TOPICS = {
    "courses": ["cours", "courses", "course", "matieres", "matiere", "modules", "module"],
    "exams": ["examens", "examen", "exams", "exam", "controles", "controle"],
    "timetable": ["emploi temps", "timetable", "schedule", "planning", "horaires", "horaire"],
    "registration": ["inscription", "inscriptions", "registration"],
}
UNKNOWN = {"je ne sais pas", "je sais pas", "jsp", "aucune idee", "i don t know",
           "i dont know", "idk", "ma 3reft", "ma3reftch", "ma3rftch"}
MENU = ["Liste des cours", "Les examens", "Emploi du temps", "Inscription"]


def _courses(kb):
    return [r["name"] for r in kb._records("courses") if r.get("name")]


def _reply(text, intent, category, suggestions, pending=None):
    return {"text": text, "intent": intent, "category": category,
            "suggestions": suggestions, "pending": pending}


def understand(message, pending, kb):
    """-> réponse guidée, ou None pour laisser le modèle répondre."""
    if not hasattr(kb, "_records"):  # mode démo
        return None
    norm = normalize(message)

    if norm in UNKNOWN:
        if pending and "course" not in pending["entities"]:
            return _reply("Pas de problème. Choisissez un cours dans la liste :",
                          pending["intent"], pending["category"], _courses(kb), pending)
        return _reply("Pas de problème ! Choisissez un sujet :", "help", "general", MENU)

    subject = " ".join(w for w in norm.split() if w not in FILLER)

    if subject in TOPICS["courses"]:
        res = kb.answer("course_list", {})
        return _reply(res["text"], "course_list", "courses", _courses(kb))

    if subject in TOPICS["exams"]:
        exams = sorted(kb._records("exams"), key=lambda e: str(e.get("date", "")))
        if not exams:
            return _reply("Je n'ai aucun examen dans ma base.", "exam_date", "exams", MENU)
        lines = [f"- {e.get('course')} : {'/'.join(reversed(str(e.get('date', '?')).split('-')))} à {e.get('time', '?')}, "
                 f"{e.get('room', 'salle inconnue')}" for e in exams]
        text = kb._wrap("Examens enregistrés :\n" + "\n".join(lines), "exams")
        return _reply(text, "exam_date", "exams",
                      [f"Date de l'examen {e.get('course')}" for e in exams])

    if subject in TOPICS["timetable"]:
        res = kb.answer("timetable_week", {})
        return _reply(res["text"], "timetable_week", "timetable", MENU)

    if subject in TOPICS["registration"]:
        return _reply("Que voulez-vous savoir sur l'inscription ?",
                      "registration_procedure", "registration",
                      ["Quels documents pour l'inscription ?",
                       "Quelle est la date limite d'inscription ?",
                       "Quels sont les frais d'inscription ?"])

    course = kb._course_universe().get(subject)
    if course:
        return _reply(f"Que voulez-vous savoir sur le cours {course} ?",
                      "course_content", "courses",
                      [f"Date de l'examen {course}", f"Salle du cours {course}",
                       f"Qui enseigne le cours {course} ?"])
    return None
