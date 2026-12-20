import pytest

from src.chatbot.engine import ChatbotEngine
from src.chatbot.fakes import FakePredictor, FakeKnowledgeBase, fake_extract_entities

REQUIRED_KEYS = {"text", "intent", "category", "confidence", "status", "top_k"}


@pytest.fixture
def engine():
    return ChatbotEngine(FakePredictor(), fake_extract_entities, FakeKnowledgeBase())


@pytest.fixture
def session(engine):
    return engine.new_session()


def test_contract_keys(engine, session):
    out = engine.respond("Quand est l'examen de SGBD ?", session)
    assert REQUIRED_KEYS <= set(out.keys())


def test_info_found(engine, session):
    out = engine.respond("Quand est l'examen de SGBD ?", session)
    assert out["status"] == "ok"
    assert out["intent"] == "exam_date"
    assert out["category"] == "exams"


def test_missing_info_then_followup(engine, session):
    first = engine.respond("Quand est l'examen ?", session)
    assert first["status"] == "missing_info"
    assert session["pending"] is not None

    second = engine.respond("SGBD", session)
    assert second["status"] == "ok"
    assert "sgbd" in second["text"].lower()
    assert session["pending"] is None


def test_out_of_scope(engine, session):
    out = engine.respond("quel temps fait-il ?", session)
    assert out["status"] == "out_of_scope"


def test_low_confidence(engine, session):
    out = engine.respond("test_low_confidence", session)
    assert out["status"] == "low_confidence"


@pytest.mark.parametrize("msg", ["", "   ", None])
def test_empty_message(engine, session, msg):
    out = engine.respond(msg, session)
    assert out["status"] == "empty_message"


def test_kb_error_is_handled(session):
    class BrokenKB:
        def answer(self, intent, entities):
            raise RuntimeError("KB cassée")

    engine = ChatbotEngine(FakePredictor(), fake_extract_entities, BrokenKB())
    out = engine.respond("Quand est l'examen de SGBD ?", session)
    assert out["status"] == "error"
    assert set(out.keys()) >= REQUIRED_KEYS


def test_predictor_error_is_handled(session):
    class BrokenPredictor:
        def predict(self, text, top_k=3):
            raise ValueError("modèle absent")

    engine = ChatbotEngine(BrokenPredictor(), fake_extract_entities, FakeKnowledgeBase())
    out = engine.respond("bonjour", session)
    assert out["status"] == "error"


def test_session_history_is_trimmed():
    engine = ChatbotEngine(FakePredictor(), fake_extract_entities,
                           FakeKnowledgeBase(), max_history=3)
    session = engine.new_session()
    for _ in range(6):
        engine.respond("bonjour", session)
    assert len(session["history"]) == 3


def test_works_without_session(engine):
    out = engine.respond("bonjour")
    assert out["status"] == "ok"