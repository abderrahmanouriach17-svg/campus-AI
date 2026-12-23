"""Fichiers, quiz, planning de révision et avis sur les réponses."""
import base64
import csv
import json
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st

FEEDBACK = Path(__file__).resolve().parents[1] / "data" / "feedback.csv"
TYPES = {"pdf": "application/pdf", "png": "image/png", "jpg": "image/jpeg",
         "jpeg": "image/jpeg", "txt": "text/plain"}
MAX_BYTES = 5 * 1024 * 1024


def records(engine, name):
    return engine.kb._records(name) if hasattr(engine.kb, "_records") else []


def make_quiz(engine, subject, count, filedata):
    prompt = (f"Create {count} multiple-choice revision questions, in French, about: "
              f"{subject or 'the attached file'}. Reply with JSON only, no other text: "
              '[{"question": "...", "options": ["...", "...", "...", "..."], '
              '"answer": 0, "explanation": "..."}] where answer is the index of the '
              "correct option.")
    raw = engine.ask(prompt, filedata)
    quiz = json.loads(raw[raw.index("["):raw.rindex("]") + 1])
    for q in quiz:
        if not (len(q["options"]) >= 2 and 0 <= int(q["answer"]) < len(q["options"])):
            raise ValueError("quiz mal formé")
    return quiz


@st.dialog("Quiz de révision", width="large")
def quiz_dialog(engine):
    if not hasattr(engine, "ask"):
        st.info("Le quiz a besoin de l'IA : définissez GEMINI_API_KEY.")
        return
    filedata = st.session_state.session.get("file")
    courses = [r["name"] for r in records(engine, "courses")]
    course = st.selectbox("Matière", ["(fichier ou sujet libre)"] + courses)
    topic = st.text_input("Chapitre ou sujet précis (facultatif)")
    count = st.slider("Nombre de questions", 3, 10, 5)
    if st.button("Générer le quiz", type="primary"):
        subject = " - ".join(x for x in (course if course in courses else "", topic) if x)
        if not subject and not filedata:
            st.warning("Choisissez une matière, un sujet ou ajoutez un fichier.")
        else:
            try:
                with st.spinner("Préparation des questions..."):
                    st.session_state.quiz = make_quiz(engine, subject, count, filedata)
                st.session_state.quiz_id = st.session_state.get("quiz_id", 0) + 1
                st.session_state.corrected = False
            except Exception as exc:
                st.error(f"Impossible de générer le quiz, réessayez. ({str(exc)[:150]})")

    quiz = st.session_state.get("quiz")
    if not quiz:
        return
    picks = []
    for i, q in enumerate(quiz):
        picks.append(st.radio(f"{i + 1}. {q['question']}", range(len(q["options"])),
                              format_func=lambda n, q=q: q["options"][n], index=None,
                              key=f"quiz{st.session_state.quiz_id}_{i}"))
    if st.button("Corriger"):
        st.session_state.corrected = True
    if st.session_state.get("corrected"):
        score = sum(p == int(q["answer"]) for p, q in zip(picks, quiz))
        st.subheader(f"Score : {score}/{len(quiz)}")
        for i, (p, q) in enumerate(zip(picks, quiz)):
            box = st.success if p == int(q["answer"]) else st.error
            box(f"{i + 1}. {q['options'][int(q['answer'])]} : {q.get('explanation', '')}")


def make_plan(exams, hours, today, horizon=60):
    """exams: [(matière, date)] -> [{Jour, Programme}] ; plus l'examen est proche,
    plus la matière reçoit d'heures, sans oublier les autres."""
    credit = {name: 0.0 for name, _ in exams}
    last = max(day for _, day in exams)
    plan = []
    for offset in range(min((last - today).days, horizon)):
        day = today + timedelta(days=offset)
        weights = {n: 1 / (d - day).days ** 0.5 for n, d in exams if d > day}
        total = sum(weights.values())
        done = {}
        for _ in range(hours):
            for n, w in weights.items():
                credit[n] += w / total
            pick = max(weights, key=lambda n: credit[n])
            credit[pick] -= 1
            done[pick] = done.get(pick, 0) + 1
        plan.append({"Jour": day.strftime("%d/%m/%Y"),
                     "Programme": ", ".join(f"{n} ({h} h)" for n, h in done.items())})
    return plan


@st.dialog("Planning de révision", width="large")
def planner_dialog(engine):
    st.caption("Vérifiez les dates : les examens préremplis sont des données fictives.")
    rows = []
    for e in records(engine, "exams"):
        try:
            rows.append({"Matière": e["course"], "Date": date.fromisoformat(e["date"])})
        except (KeyError, ValueError):
            pass
    table = st.data_editor(
        pd.DataFrame(rows, columns=["Matière", "Date"]), num_rows="dynamic",
        hide_index=True, key="exam_table",
        column_config={"Matière": st.column_config.TextColumn(),
                       "Date": st.column_config.DateColumn(format="DD/MM/YYYY")})
    hours = st.slider("Heures de révision par jour", 1, 8, 2)
    exams = []
    for name, day in table.itertuples(index=False):
        if pd.notna(name) and pd.notna(day):
            day = pd.Timestamp(day).date()
            if day > date.today():
                exams.append((str(name), day))
    if not exams:
        st.info("Ajoutez au moins un examen à venir.")
        return
    for name, day in sorted(exams, key=lambda x: x[1]):
        st.write(f"**{name}** : dans {(day - date.today()).days} jours")
    plan = pd.DataFrame(make_plan(exams, hours, date.today()))
    st.dataframe(plan, hide_index=True)
    st.download_button("Télécharger (CSV)", plan.to_csv(index=False).encode("utf-8-sig"),
                       "planning_revision.csv", "text/csv", on_click="ignore")


def read_input(engine, value):
    """Texte (et fichier joint) venant de la barre d'écriture."""
    if value is None or isinstance(value, str):
        return value
    text = value.text.strip()
    if value.files:
        upload = value.files[0]
        ext = upload.name.rsplit(".", 1)[-1].lower()
        if not hasattr(engine, "ask"):
            st.toast("La lecture de fichiers a besoin de l'IA (GEMINI_API_KEY).")
        elif upload.size > MAX_BYTES or ext not in TYPES:
            st.toast("Fichier refusé (PDF, image ou texte, 5 Mo maximum).")
        else:
            st.session_state.attached = {
                "chat": st.session_state.chat_id, "name": upload.name,
                "file": {"mimeType": TYPES[ext],
                         "data": base64.b64encode(upload.getvalue()).decode("ascii")}}
            st.session_state.session["file"] = st.session_state.attached["file"]
            text = text or "Résume ce fichier."
    return text or None


def tools(engine):
    """Barre du bas : quiz, planning et zone d'écriture avec envoi de fichier."""
    st.session_state.session.pop("file", None)
    attached = st.session_state.get("attached")
    if attached and attached["chat"] != st.session_state.chat_id:
        attached = None
    with st.bottom:
        if attached and st.button(f"{attached['name']}  ✕", icon=":material/attach_file:",
                                  help="Retirer le fichier", key="remove_file"):
            st.session_state.pop("attached")
            attached = None
        if attached:
            st.session_state.session["file"] = attached["file"]
        with st.container(horizontal=True, vertical_alignment="center", gap="small"):
            quiz = st.button("", icon=":material/quiz:", help="Quiz de révision",
                             key="tool_quiz")
            plan = st.button("", icon=":material/calendar_month:",
                             help="Planning de révision", key="tool_plan")
            value = st.chat_input("Écrivez votre question...", accept_file=True,
                                  file_type=list(TYPES))
    if quiz:
        quiz_dialog(engine)
    if plan:
        planner_dialog(engine)
    return read_input(engine, value)


def feedback(messages, chat_id):
    if not messages or messages[-1]["role"] != "assistant":
        return
    key = f"fb_{chat_id}_{len(messages)}"
    rating = st.feedback("thumbs", key=key)
    if rating is None or st.session_state.get("saved_" + key) == rating:
        return
    FEEDBACK.parent.mkdir(parents=True, exist_ok=True)
    new = not FEEDBACK.exists()
    question = messages[-2]["text"] if len(messages) > 1 else ""
    with FEEDBACK.open("a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        if new:
            writer.writerow(["date", "question", "reponse", "avis"])
        writer.writerow([datetime.now().isoformat(timespec="seconds"), question,
                         messages[-1]["text"], "bon" if rating == 1 else "mauvais"])
    st.session_state["saved_" + key] = rating
    st.toast("Merci pour votre avis !")
