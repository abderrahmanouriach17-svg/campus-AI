import pytest

from src.chatbot.factory import build_engine


def test_fake_mode_builds_working_engine():
    engine = build_engine(mode="fake")
    assert engine.mode == "fake"
    out = engine.respond("Quand est l'examen de SGBD ?", engine.new_session())
    assert out["status"] == "ok"


def test_invalid_mode_raises():
    with pytest.raises(ValueError):
        build_engine(mode="turbo")


def test_mode_from_environment(monkeypatch):
    monkeypatch.setenv("CHATBOT_MODE", "fake")
    assert build_engine().mode == "fake"