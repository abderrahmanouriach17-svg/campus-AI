import pytest

from src.kb.entities import extract_entities, canonical_exam_type

COURSES = ["Base de données", ("sgbd", "Base de données"), "Programmation Python"]


def ex(text, **kw):
    kw.setdefault("course_names", COURSES)
    return extract_entities(text, **kw)


def test_empty_returns_dict():
    for t in ["", "   ", None, "bonjour"]:
        assert extract_entities(t, course_names=[]) == {}


def test_course_from_catalog_and_alias():
    assert ex("Quand est l'examen de SGBD ?")["course"] == "Base de données"
    assert ex("prof de programmation python")["course"] == "Programmation Python"


def test_course_fallback_pattern():
    assert extract_entities("Quand est l'examen de réseaux ?", course_names=[])["course"] == "reseaux"
    assert "course" not in extract_entities("cours de demain", course_names=[])
    assert "course" not in extract_entities("examen de rattrapage", course_names=[])


@pytest.mark.parametrize("text,day", [("emploi du temps du Lundi", "lundi"), ("cours jeudi", "jeudi")])
def test_day(text, day):
    assert ex(text)["day"] == day


def test_dates():
    from datetime import date
    assert ex("le 12/01/2027")["date"] == "2027-01-12"
    assert ex("le 5 février 2027")["date"] == "2027-02-05"
    assert ex("le 2027-03-04")["date"] == "2027-03-04"
    assert ex("demain", today=date(2026, 12, 19))["date"] == "2026-12-20"
    assert "date" not in ex("le 31/02/2027")


@pytest.mark.parametrize("text,group", [("groupe A", "A"), ("groupe 2", "2"), ("G1", "1"), ("groupe b2", "B2")])
def test_group(text, group):
    assert ex(text)["group"] == group


def test_exam_type():
    assert ex("examen final")["exam_type"] == "examen_final"
    assert ex("contrôle continu")["exam_type"] == "controle_continu"
    assert ex("session de rattrapage")["exam_type"] == "rattrapage"
    assert "exam_type" not in ex("quand est l'examen ?")


def test_canonical_exam_type():
    assert canonical_exam_type("Examen final") == "examen_final"
    assert canonical_exam_type("examen_final") == "examen_final"
    assert canonical_exam_type(None) is None


def test_full_sentence():
    out = ex("Examen final de SGBD le 12/01/2027 groupe A lundi")
    assert set(out) == {"course", "day", "date", "group", "exam_type"}
