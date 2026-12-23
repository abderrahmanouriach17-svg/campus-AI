import sys
from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

APP = str(Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py")


@pytest.fixture
def at(monkeypatch, tmp_path):
    monkeypatch.setenv("CHATBOT_MODE", "fake")
    monkeypatch.setenv("CAMPUSAI_DB", str(tmp_path / "test.db"))
    sys.modules.pop("store", None)
    app = AppTest.from_file(APP, default_timeout=30)
    app.session_state["user"] = "test"
    return app.run()


def test_chat_and_history(at):
    at.chat_input[0].set_value("Quand est l'examen de SGBD ?").run()
    assert not at.exception
    assert len(at.session_state["messages"]) == 2
    at.button(key="new").click().run()
    assert at.session_state["messages"] == []


def test_logout(at):
    at.button(key="logout").click().run()
    assert not at.exception
    assert "user" not in at.session_state