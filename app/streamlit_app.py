"""CampusAI : interface Streamlit (comptes, historique, partage).

Lancement : streamlit run app/streamlit_app.py
Mode : variable CHATBOT_MODE = fake (défaut) | real.
"""
import html
import os
import sys
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "app")]

import streamlit as st  # noqa: E402

import features  # noqa: E402
import store  # noqa: E402
from src.chatbot.factory import build_engine  # noqa: E402
from theme import apply_theme  # noqa: E402

QUESTIONS = [
    "Quelle est la liste des cours ?",
    "Quand est l'examen de UML ?",
    "Quels sont les horaires des cours pour mardi ?",
    "Quels sont les documents d'inscription ?",
]


@st.cache_resource(show_spinner="Chargement de CampusAI...")
def load_engine(mode):
    return build_engine(mode=mode)


def new_chat(engine):
    st.session_state.chat_id = uuid.uuid4().hex
    st.session_state.session = engine.new_session()
    st.session_state.messages = []


AVATARS = {"user": ":material/person:", "assistant": ":material/school:"}


def show(messages):
    for msg in messages:
        with st.chat_message(msg["role"], avatar=AVATARS[msg["role"]]):
            st.write(msg["text"])


def transcript(messages):
    return "\n\n".join(
        f"{'Moi' if m['role'] == 'user' else 'CampusAI'} : {m['text']}" for m in messages)


def login_page():
    st.html("<div class='hero'><span class='badge'>CampusAI · EST Tétouan</span>"
            "<div class='title'>Votre vie étudiante,<br>en une question.</div>"
            "<div class='sub'>Cours, examens, emploi du temps et révisions.</div></div>")
    with st.container(key="auth"):
        login, signup = st.tabs(["Se connecter", "Créer un compte"])
        with login, st.form("login"):
            name = st.text_input("Nom d'utilisateur").strip().lower()
            password = st.text_input("Mot de passe", type="password")
            if st.form_submit_button("Se connecter", type="primary", width="stretch"):
                if store.check_user(name, password):
                    st.session_state.user = name
                    st.rerun()
                st.error("Nom d'utilisateur ou mot de passe incorrect.")
        with signup, st.form("signup"):
            name = st.text_input("Choisissez un nom d'utilisateur").strip().lower()
            password = st.text_input("Choisissez un mot de passe (8 caractères minimum)",
                                     type="password")
            if st.form_submit_button("Créer mon compte", type="primary", width="stretch"):
                if not name or len(password) < 8:
                    st.error("Entrez un nom et un mot de passe d'au moins 8 caractères.")
                elif store.create_user(name, password):
                    st.session_state.user = name
                    st.rerun()
                else:
                    st.error("Ce nom est déjà utilisé.")


def share_menu(user, messages):
    """Icône de partage en haut à droite."""
    with st.popover("", icon=":material/ios_share:", help="Partager la conversation"):
        st.write("**Copier** avec l'icône en haut à droite du cadre.")
        st.code(transcript(messages), language=None, wrap_lines=True, height=160)
        if st.button("Créer un lien de partage", width="stretch"):
            code = store.share_chat(st.session_state.chat_id, user)
            st.write("Toute personne qui a ce lien peut lire la conversation.")
            st.code(f"{st.context.url.split('?')[0]}?share={code}",
                    language=None, wrap_lines=True)


def sidebar(engine, user):
    with st.sidebar:
        st.write(f"Connecté : **{user}**")
        if st.button("Nouvelle conversation", icon=":material/add:", width="stretch",
                     key="new"):
            new_chat(engine)
            st.rerun()
        st.subheader("Historique")
        chats = store.list_chats(user)
        if not chats:
            st.caption("Vos conversations apparaîtront ici.")
        for chat_id, title in chats:
            if st.button(title, key=chat_id, width="stretch", type="tertiary"):
                new_chat(engine)
                st.session_state.chat_id = chat_id
                st.session_state.messages = store.load_chat(chat_id, user)
                st.rerun()
        st.divider()
        if st.button("Se déconnecter", icon=":material/logout:", width="stretch",
                     key="logout"):
            st.session_state.clear()
            st.rerun()


def main():
    st.set_page_config(page_title="CampusAI", page_icon=str(ROOT / "assets" / "mark.png"))
    apply_theme()
    # logo à gauche, partage à droite (reste sur une ligne sur mobile)
    top = st.container(horizontal=True, horizontal_alignment="distribute",
                       vertical_alignment="center")
    if "user" in st.session_state or "share" in st.query_params:
        top.image(str(ROOT / "assets" / "logo.png"), width=170)

    # Lien de partage : lecture seule, sans connexion
    token = st.query_params.get("share")
    if token:
        messages = store.shared_chat(token)
        if messages is None:
            st.error("Ce lien de partage n'existe pas.")
        else:
            st.caption("Conversation partagée (lecture seule)")
            show(messages)
        return

    if "user" not in st.session_state:
        login_page()
        return

    mode = os.getenv("CHATBOT_MODE", "fake").strip().lower()
    try:
        engine = load_engine(mode)
    except (RuntimeError, ValueError) as exc:
        st.error(f"Impossible de démarrer le chatbot : {exc}")
        st.stop()
    if "messages" not in st.session_state:
        new_chat(engine)
    if mode == "fake":
        st.warning("Mode démo : composants simulés et données fictives.")

    user = st.session_state.user
    sidebar(engine, user)
    messages = st.session_state.messages
    typed = features.tools(engine)
    prompt = typed or st.session_state.pop("clicked", None)

    if not messages and not prompt:
        st.html(f"<div class='hello'><div class='name'>Bonjour, <span>"
                f"{html.escape(user.title())}</span></div>"
                f"<div class='sub'>Comment puis-je vous aider aujourd'hui ?</div></div>")
        columns = st.columns(2)
        for i, question in enumerate(QUESTIONS):
            if columns[i % 2].button(question, key=f"q{i}", width="stretch"):
                st.session_state.clicked = question
                st.rerun()

    if prompt:
        show(messages + [{"role": "user", "text": prompt}])
        with st.chat_message("assistant", avatar=AVATARS["assistant"]):
            st.html("<span class='thinking'>CampusAI réfléchit...</span>")
        started = time.monotonic()
        out = engine.respond(prompt, st.session_state.session)
        time.sleep(max(0, 0.9 - (time.monotonic() - started)))  # laisse lire la phrase
        messages.append({"role": "user", "text": prompt})
        messages.append({"role": "assistant", "text": out["text"]})
        store.save_chat(st.session_state.chat_id, user, messages)
        options = out.get("suggestions", [])
        if out["status"] == "low_confidence":
            options = ["Liste des cours", "Les examens", "Emploi du temps", "Inscription"]
        elif out["status"] == "missing_info" and out["text"] == "Pour quel cours ?":
            options = [r["name"] for r in engine.kb._records("courses")] \
                if hasattr(engine.kb, "_records") else []
        st.session_state.suggestions = ((st.session_state.chat_id, len(messages)), options)
        st.rerun()

    if messages and not prompt:
        with top:
            share_menu(user, messages)
    show(messages)

    features.feedback(messages, st.session_state.chat_id)

    saved = st.session_state.get("suggestions")
    if saved and saved[0] == (st.session_state.chat_id, len(messages)):
        for i, label in enumerate(saved[1]):
            if st.button(label, key=f"s{i}"):
                st.session_state.clicked = label
                st.rerun()


main()
