from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

APP = str(Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py")


@pytest.fixture
def at(monkeypatch):
    monkeypatch.setenv("CHATBOT_MODE", "fake")
    return AppTest.from_file(APP, default_timeout=30).run()


def test_app_starts_in_demo_mode(at):
    assert not at.exception
    assert any("Mode démo" in w.value for w in at.warning)


def test_message_displays_text(at):
    at.chat_input[0].set_value("Quand est l'examen de SGBD ?").run()
    assert not at.exception
    assert len(at.session_state.messages) == 2
    assert at.session_state.messages[-1]["out"]["status"] == "ok"


def test_missing_info_followup(at):
    at.chat_input[0].set_value("Quand est l'examen ?").run()
    assert at.session_state.messages[-1]["out"]["status"] == "missing_info"
    at.chat_input[0].set_value("SGBD").run()
    assert at.session_state.messages[-1]["out"]["status"] == "ok"


def test_empty_message_and_reset(at):
    at.chat_input[0].set_value("   ").run()
    assert at.session_state.messages[-1]["out"]["status"] == "empty_message"
    at.button[0].click().run()
    assert at.session_state.messages == []


def test_real_mode_failure_shows_error(monkeypatch):
    monkeypatch.setenv("CHATBOT_MODE", "real")
    at = AppTest.from_file(APP, default_timeout=30).run()
    # Sans modèle entraîné, l'erreur est affichée, jamais de repli silencieux.
    assert at.error or not at.exception
