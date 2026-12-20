"""Interface Streamlit du chatbot étudiant.

Lancement (depuis la racine du projet) :
    streamlit run app/streamlit_app.py

Mode : variable d'environnement CHATBOT_MODE = fake (défaut) | real.
Contrat : l'interface affiche toujours `text`, quel que soit le statut
(docs/CONTRACT.md, section 7).
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from src.chatbot.factory import build_engine  # noqa: E402

STATUS_LABELS = {
    "ok": "Information trouvée",
    "missing_info": "Précision demandée",
    "not_found": "Information absente de la base",
    "ambiguous": "Question ambiguë",
    "low_confidence": "Confiance faible",
    "out_of_scope": "Hors périmètre",
    "empty_message": "Message vide",
    "error": "Erreur",
}

WELCOME = (
    "Bonjour ! Posez-moi vos questions sur les cours, les examens, "
    "l'emploi du temps ou les inscriptions."
)


@st.cache_resource(show_spinner="Chargement du chatbot...")
def load_engine(mode):
    return build_engine(mode=mode)


def format_debug(out):
    """Texte de détail (intention, confiance, statut) d'une réponse du moteur."""
    lines = [
        f"Statut : {STATUS_LABELS.get(out.get('status'), out.get('status'))}",
        f"Intention : {out.get('intent')}",
        f"Catégorie : {out.get('category')}",
        f"Confiance : {float(out.get('confidence', 0.0)):.2f}",
    ]
    for item in out.get("top_k") or []:
        lines.append(f"  - {item.get('intent')} ({float(item.get('confidence', 0.0)):.2f})")
    return "\n".join(lines)


def reset_conversation(engine):
    st.session_state.session = engine.new_session()
    st.session_state.messages = []


def main():
    st.set_page_config(page_title="Chatbot étudiant", page_icon="🎓")
    st.title("🎓 Assistant étudiant")

    mode = os.getenv("CHATBOT_MODE", "fake").strip().lower()
    try:
        engine = load_engine(mode)
    except (RuntimeError, ValueError) as exc:
        st.error(f"Impossible de démarrer le chatbot : {exc}")
        st.stop()

    if "session" not in st.session_state:
        reset_conversation(engine)

    if getattr(engine, "mode", mode) == "fake":
        st.warning("Mode démo : composants simulés et données fictives.")

    with st.sidebar:
        st.header("Options")
        show_debug = st.checkbox("Afficher les détails techniques", value=False)
        if st.button("Nouvelle conversation"):
            reset_conversation(engine)
            st.rerun()
        st.caption(f"Mode : {getattr(engine, 'mode', mode)}")

    with st.chat_message("assistant"):
        st.write(WELCOME)

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["text"])
            if show_debug and msg.get("out"):
                st.code(format_debug(msg["out"]), language=None)

    prompt = st.chat_input("Votre question...")
    if prompt is not None:
        out = engine.respond(prompt, st.session_state.session)
        st.session_state.messages.append({"role": "user", "text": prompt})
        st.session_state.messages.append({"role": "assistant", "text": out["text"], "out": out})
        st.rerun()


main()
