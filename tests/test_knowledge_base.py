import json
from functools import partial

import pytest

from src.chatbot.engine import ChatbotEngine
from src.kb.entities import extract_entities
from src.kb.knowledge_base import KnowledgeBase

# Données de TEST (fictives) : écrites dans un dossier temporaire uniquement.
COURSES = {"demo": True, "source": "test", "records": [
    {"name": "Base de données", "aliases": ["SGBD"], "teacher": "Prof Test", "credits": 4},
    {"name": "Programmation Python", "aliases": ["Python"]},
    {"name": "Programmation Java"},
]}
EXAMS = {"demo": True, "source": "test", "records": [
    {"course": "Base de données", "exam_type": "examen_final", "date": "2027-01-12", "time": "09:00", "room": "A1"},
    {"course": "Base de données", "exam_type": "rattrapage", "date": "2027-02-01"},
    {"course": "Programmation Python", "exam_type": "examen_final", "date": "2027-01-15"},
]}
TIMETABLE = {"demo": True, "source": "test", "records": [
    {"group": "A", "day": "lundi", "start": "08:30", "end": "10:30", "course": "Programmation Python", "room": "B2"},
    {"group": "B", "day": "mardi", "start": "10:30", "end": "12:30", "course": "Base de données", "room": "B3"},
], "changes": [], "calendar": []}
REGISTRATION = {"demo": True, "source": "test", "items": {"documents": ["CIN", "Photo"], "fees": "100"}}


@pytest.fixture
def kb(tmp_path):
    for name, data in [("courses", COURSES), ("exams", EXAMS), ("timetable", TIMETABLE),
                       ("registration", REGISTRATION)]:
        (tmp_path / f"{name}.json").write_text(json.dumps(data), encoding="utf-8")
    return KnowledgeBase(data_dir=tmp_path)


def check_contract(res):
    assert set(res) == {"status", "text", "missing", "source"}
    assert res["status"] in {"found", "missing_info", "not_found", "ambiguous"}
    assert isinstance(res["missing"], list) and isinstance(res["text"], str)


def test_empty_kb_is_not_found(tmp_path):
    res = KnowledgeBase(data_dir=tmp_path).answer("exam_date", {"course": "SGBD"})
    check_contract(res)
    assert res["status"] == "not_found"


def test_real_data_dir_loads():
    res = KnowledgeBase(data_dir="data/kb").answer("course_list", {})
    assert res["status"] == "not_found"


def test_invalid_json_raises(tmp_path):
    (tmp_path / "courses.json").write_text("{oops", encoding="utf-8")
    with pytest.raises(ValueError):
        KnowledgeBase(data_dir=tmp_path)


def test_found_exam_via_alias_and_demo_flag(kb):
    res = kb.answer("exam_date", {"course": "sgbd", "exam_type": "examen_final"})
    check_contract(res)
    assert res["status"] == "found"
    assert "12/01/2027" in res["text"] and "09:00" in res["text"]
    assert res["text"].startswith("[DONNÉE FICTIVE]")
    assert "fictives" in res["source"]


def test_missing_course(kb):
    res = kb.answer("exam_date", {})
    assert res["status"] == "missing_info" and res["missing"] == ["course"]


def test_unknown_course_not_found(kb):
    assert kb.answer("exam_date", {"course": "Chimie"})["status"] == "not_found"


def test_ambiguous_course(kb):
    res = kb.answer("course_teacher", {"course": "programmation"})
    assert res["status"] == "ambiguous" and res["missing"] == ["course"]


def test_ambiguous_exam_type(kb):
    res = kb.answer("exam_date", {"course": "Base de données"})
    assert res["status"] == "ambiguous" and res["missing"] == ["exam_type"]


def test_exam_type_filter_and_not_found(kb):
    assert kb.answer("exam_date", {"course": "Python", "exam_type": "rattrapage"})["status"] == "not_found"
    assert kb.answer("exam_location", {"course": "Python"})["status"] == "not_found"  # pas de salle


def test_course_fields(kb):
    assert "Prof Test" in kb.answer("course_teacher", {"course": "SGBD"})["text"]
    assert kb.answer("course_credits", {"course": "Python"})["status"] == "not_found"
    assert kb.answer("course_list", {})["status"] == "found"


def test_timetable(kb):
    assert kb.answer("timetable_day", {})["missing"] == ["day"]
    assert kb.answer("timetable_day", {"day": "lundi"})["missing"] == ["group"]
    res = kb.answer("timetable_day", {"day": "lundi", "group": "A"})
    assert res["status"] == "found" and "B2" in res["text"]
    assert kb.answer("timetable_day", {"day": "jeudi", "group": "A"})["status"] == "not_found"
    assert kb.answer("timetable_week", {"group": "B"})["status"] == "found"
    assert "B2" in kb.answer("timetable_room", {"course": "Python"})["text"]
    assert kb.answer("timetable_changes", {})["status"] == "not_found"
    assert kb.answer("timetable_calendar", {})["status"] == "not_found"


def test_registration_and_general(kb):
    assert "CIN" in kb.answer("registration_documents", {})["text"]
    assert kb.answer("registration_deadline", {})["status"] == "not_found"
    for intent in ("greeting", "goodbye", "thanks", "help"):
        res = kb.answer(intent, None)
        check_contract(res)
        assert res["status"] == "found"


def test_unknown_intent(kb):
    assert kb.answer("inconnu", {})["status"] == "not_found"
    assert kb.answer(None, {})["status"] == "not_found"


def test_integration_with_engine(kb, tmp_path):
    """KB + extracteur réels avec un prédicteur simulé : question de précision puis réponse."""
    class P:
        def predict(self, text, top_k=3):
            return {"intent": "exam_date", "category": "exams", "confidence": 0.9,
                    "top_k": [], "is_oos": False}

    engine = ChatbotEngine(P(), partial(extract_entities, course_names=[("python", "Programmation Python"), "Programmation Java"]), kb)
    session = engine.new_session()
    out = engine.respond("Quand est l'examen ?", session)
    assert out["status"] == "missing_info"
    out = engine.respond("Python", session)  # complète la question en attente
    assert out["status"] == "ok" and "15/01/2027" in out["text"]
