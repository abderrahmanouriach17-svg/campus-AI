"""Agent conversationnel : le BiLSTM détecte l'intention, Gemini rédige la réponse."""
import json
import logging
import os
import urllib.error
import urllib.request

logger = logging.getLogger(__name__)

URL = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
DEFAULT_MODEL = "gemini-3.5-flash-lite"

SYSTEM = """You are CampusAI, a friendly assistant for students of EST Tetouan.
- Reply in the user's language (French, English or Moroccan Darija).
- Talk naturally and warmly, like a helpful person. Use the conversation history.
- Read the whole message and answer exactly what is asked. If it is unclear, ask one short question.
- You may chat, explain course subjects, and help with studying.
- For facts about this school (courses, exams, rooms, dates, fees, teachers, registration),
  use ONLY the SCHOOL DATA below. Never invent them. If missing, say so and suggest
  contacting the scolarite.
- Data marked "demo": true is fictional example data: say so when you use it.
- Keep answers short unless the user asks for detail.
- End with one last line: SUGGESTIONS: first follow-up | second follow-up
  (short messages the user might send next, in the user's language)."""


def get_setting(name, default=None):
    if os.getenv(name):
        return os.getenv(name)
    try:  # secrets de Streamlit Community Cloud
        import streamlit as st
        return st.secrets.get(name, default)
    except Exception:
        return default


def call_gemini(key, system, contents):
    model = get_setting("GEMINI_MODEL", DEFAULT_MODEL)
    body = {"systemInstruction": {"parts": [{"text": system}]}, "contents": contents}
    request = urllib.request.Request(
        URL.format(model), data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            data = json.load(response)
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"Gemini {exc.code}: {exc.read().decode('utf-8', 'replace')[:400]}")
    parts = data["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()


def split_suggestions(answer):
    text, marker, tail = answer.rpartition("SUGGESTIONS:")
    if not marker:
        return answer, []
    return text.strip(" *\n"), [s.strip(" *") for s in tail.split("|") if s.strip(" *")][:3]


class AgentEngine:
    def __init__(self, base, key):
        self.base = base
        self.key = key

    def __getattr__(self, name):
        return getattr(self.base, name)

    def ask(self, prompt, filedata=None):
        parts = ([{"inlineData": filedata}] if filedata else []) + [{"text": prompt}]
        return call_gemini(self.key, "You are a precise study assistant for students.",
                           [{"role": "user", "parts": parts}])

    def respond(self, message, session=None):
        session = self.base.new_session() if session is None else session
        previous = list(session["history"])[-8:]
        result = self.base.respond(message, session)  # intention + réponse de secours
        if result["status"] in ("empty_message", "error"):
            return result
        contents = []
        for turn in previous:
            contents.append({"role": "user", "parts": [{"text": turn["user"]}]})
            contents.append({"role": "model", "parts": [{"text": turn["bot"]}]})
        parts = [{"text": message.strip()}]
        if session.get("file"):
            parts.insert(0, {"inlineData": session["file"]})
        contents.append({"role": "user", "parts": parts})
        school = json.dumps(self.base.kb._data, ensure_ascii=False)
        try:
            answer = call_gemini(self.key, f"{SYSTEM}\n\nSCHOOL DATA:\n{school}", contents)
            text, suggestions = split_suggestions(answer)
            if not text:
                return result
        except Exception as exc:
            logger.warning("API indisponible, réponse locale utilisée : %s", exc)
            if session.get("file"):
                return {**result, "status": "ok", "suggestions": [],
                        "text": "Je ne peux pas lire le fichier pour le moment "
                                "(IA indisponible). Réessayez."}
            return result
        session["history"][-1]["bot"] = text
        session["pending"] = None
        return {**result, "text": text, "status": "ok", "suggestions": suggestions}


def wrap(engine):
    key = get_setting("GEMINI_API_KEY")
    return AgentEngine(engine, key) if key else engine


if __name__ == "__main__":  # test de la clé : python -m src.chatbot.agent
    key = get_setting("GEMINI_API_KEY")
    if not key:
        raise SystemExit("GEMINI_API_KEY n'est pas définie.")
    print(call_gemini(key, "Reply briefly.", [{"role": "user", "parts": [{"text": "hi"}]}]))
