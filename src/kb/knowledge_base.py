"""Knowledge Base (contrat : docs/CONTRACT.md, section 6).

    kb = KnowledgeBase(data_dir="data/kb")
    kb.answer(intent, entities) -> {"status", "text", "missing", "source"}

status : found | missing_info | not_found | ambiguous

Règles : aucune information inventée. Tout ce qui n'est pas dans les fichiers
de data/kb/ donne `not_found`. Un fichier marqué "demo": true est signalé comme
donnée fictive dans la réponse. Format des fichiers : voir data/kb/README.md.
"""
import json
from datetime import date as _date
from pathlib import Path

from src.kb.entities import DAYS, canonical_exam_type
from src.nlp.preprocess import normalize

FILES = ("courses", "exams", "timetable", "registration")

_GENERAL = {
    "greeting": "Bonjour ! Je peux vous renseigner sur les cours, les examens, "
                "l'emploi du temps et les inscriptions. Que souhaitez-vous savoir ?",
    "goodbye": "Au revoir et bonne continuation dans vos études !",
    "thanks": "Avec plaisir ! N'hésitez pas si vous avez d'autres questions.",
    "help": "Je peux répondre à vos questions sur : les cours (enseignant, crédits, "
            "contenu...), les examens (date, salle, consignes...), l'emploi du temps "
            "et les inscriptions (documents, délais, frais, procédure).",
}

_COURSE_FIELDS = {
    "course_content": ("content", "Contenu du cours {course}"),
    "course_teacher": ("teacher", "Enseignant du cours {course}"),
    "course_credits": ("credits", "Crédits du cours {course}"),
    "course_resources": ("resources", "Ressources du cours {course}"),
    "course_evaluation": ("evaluation", "Évaluation du cours {course}"),
}

_EXAM_FIELDS = {
    "exam_date": "date",
    "exam_location": "room",
    "exam_instructions": "instructions",
    "exam_results": "results",
    "exam_retake": "retake",
    "exam_documents": "documents",
}

_EXAM_LABELS = {
    "date": "Date", "room": "Salle", "instructions": "Consignes",
    "results": "Résultats", "retake": "Rattrapage", "documents": "Documents requis",
}

_REGISTRATION_KEYS = {
    "registration_documents": "documents",
    "registration_deadline": "deadline",
    "registration_fees": "fees",
    "registration_procedure": "procedure",
    "registration_reenrollment": "reenrollment",
    "registration_attestation": "attestation",
}


def _r(status, text, missing=None, source=None):
    return {"status": status, "text": text, "missing": list(missing or []), "source": source}


def _fmt_value(value):
    if isinstance(value, (list, tuple)):
        return "\n".join(f"- {v}" for v in value)
    return str(value)


def _fmt_date(value):
    try:
        return _date.fromisoformat(str(value)).strftime("%d/%m/%Y")
    except ValueError:
        return str(value)


def _present(value):
    return value is not None and value != "" and value != []


class KnowledgeBase:
    def __init__(self, data_dir="data/kb"):
        self.data_dir = Path(data_dir)
        self._data = {name: self._load(name) for name in FILES}

    # ------------------------------------------------------------------
    def _load(self, name):
        path = self.data_dir / f"{name}.json"
        empty = {"demo": False, "source": None, "records": [], "items": {}}
        if not path.exists():
            return empty
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as exc:
            raise ValueError(f"Fichier KB invalide ({path}) : {exc}") from exc
        if not isinstance(data, dict):
            raise ValueError(f"Fichier KB invalide ({path}) : un objet JSON est attendu.")
        return {**empty, **data}

    def _records(self, name):
        return self._data[name]["records"]

    def _src(self, name):
        d = self._data[name]
        base = d.get("source") or f"{name}.json"
        return f"{base} (données fictives)" if d.get("demo") else base

    def _wrap(self, text, *names):
        if any(self._data[n].get("demo") for n in names):
            return "[DONNÉE FICTIVE] " + text
        return text

    # ------------------------------------------------------------------
    def answer(self, intent, entities):
        entities = entities or {}
        try:
            if intent in _GENERAL:
                return _r("found", _GENERAL[intent], [], "builtin")
            if intent == "course_list":
                return self._course_list()
            if intent in _COURSE_FIELDS:
                return self._course_field(intent, entities)
            if intent in _EXAM_FIELDS:
                return self._exam(intent, entities)
            if intent in ("timetable_day", "timetable_week"):
                return self._timetable(intent, entities)
            if intent == "timetable_room":
                return self._timetable_room(entities)
            if intent == "timetable_changes":
                return self._timetable_list("changes", "Modifications de l'emploi du temps",
                                            "Je n'ai aucune information sur des modifications "
                                            "de l'emploi du temps dans ma base.")
            if intent == "timetable_calendar":
                return self._timetable_list("calendar", "Calendrier",
                                            "Je n'ai pas de calendrier dans ma base.")
            if intent in _REGISTRATION_KEYS:
                return self._registration(intent)
        except KeyError:
            pass
        return _r("not_found", "Je n'ai pas cette information dans ma base.", [], None)

    # ---------------------------------------------------------------- courses
    def _course_universe(self):
        """alias normalisé -> nom canonique, depuis courses, exams et timetable."""
        universe = {}
        for rec in self._records("courses"):
            name = rec.get("name")
            if name:
                for alias in [name, *rec.get("aliases", [])]:
                    universe[normalize(alias)] = name
        for src in ("exams", "timetable"):
            for rec in self._records(src):
                name = rec.get("course")
                if name:
                    universe.setdefault(normalize(name), name)
        return universe

    def _resolve_course(self, value):
        """-> (statut, [noms]) avec statut 'one' | 'none' | 'many'."""
        universe = self._course_universe()
        norm = normalize(value)
        if norm in universe:
            return "one", [universe[norm]]
        names = sorted({n for a, n in universe.items() if norm and (norm in a or a in norm)})
        if len(names) == 1:
            return "one", names
        if len(names) > 1:
            return "many", names
        return "none", []

    def _course_check(self, entities):
        """Renvoie (réponse_d_erreur, nom_du_cours)."""
        value = entities.get("course")
        if not value:
            return _r("missing_info", "Pour quel cours ?", ["course"]), None
        state, names = self._resolve_course(value)
        if state == "none":
            return _r("not_found", f"Je n'ai aucune information sur le cours « {value} » "
                                   "dans ma base."), None
        if state == "many":
            return _r("ambiguous", "Plusieurs cours correspondent : " + ", ".join(names) +
                      ". Lequel voulez-vous ?", ["course"]), None
        return None, names[0]

    def _course_list(self):
        names = [r["name"] for r in self._records("courses") if r.get("name")]
        if not names:
            return _r("not_found", "Je n'ai aucune liste de cours dans ma base.")
        text = self._wrap("Cours disponibles :\n" + "\n".join(f"- {n}" for n in names), "courses")
        return _r("found", text, [], self._src("courses"))

    def _course_field(self, intent, entities):
        err, course = self._course_check(entities)
        if err:
            return err
        field, label = _COURSE_FIELDS[intent]
        rec = next((r for r in self._records("courses") if r.get("name") == course), None)
        if not rec or not _present(rec.get(field)):
            return _r("not_found", f"Je n'ai pas cette information pour le cours {course}.")
        text = self._wrap(f"{label.format(course=course)} : {_fmt_value(rec[field])}", "courses")
        return _r("found", text, [], self._src("courses"))

    # ------------------------------------------------------------------ exams
    def _exam(self, intent, entities):
        err, course = self._course_check(entities)
        if err:
            return err
        exams = [e for e in self._records("exams") if e.get("course") == course]
        if not exams:
            return _r("not_found", f"Je n'ai aucun examen enregistré pour le cours {course}.")
        wanted = canonical_exam_type(entities.get("exam_type"))
        if wanted:
            exams = [e for e in exams if canonical_exam_type(e.get("exam_type")) == wanted]
            if not exams:
                return _r("not_found", f"Je n'ai pas d'examen de ce type pour le cours {course}.")
        elif len(exams) > 1:
            types = [str(e.get("exam_type", "?")) for e in exams]
            return _r("ambiguous", f"Plusieurs examens existent pour {course} : "
                      + ", ".join(types) + ". Lequel voulez-vous ?", ["exam_type"])
        exam = exams[0]
        field = _EXAM_FIELDS[intent]
        if not _present(exam.get(field)):
            return _r("not_found", f"Je n'ai pas cette information pour l'examen de {course}.")
        value = _fmt_date(exam[field]) if field == "date" else _fmt_value(exam[field])
        if field == "date" and exam.get("time"):
            value += f" à {exam['time']}"
        text = self._wrap(f"{_EXAM_LABELS[field]} de l'examen de {course} : {value}", "exams")
        return _r("found", text, [], self._src("exams"))

    # -------------------------------------------------------------- timetable
    @staticmethod
    def _line(s):
        parts = [f"{s.get('day', '?')}"]
        if s.get("start") or s.get("end"):
            parts.append(f"{s.get('start', '?')}-{s.get('end', '?')}")
        parts.append(str(s.get("course", "?")))
        if s.get("room"):
            parts.append(f"salle {s['room']}")
        if s.get("teacher"):
            parts.append(str(s["teacher"]))
        return "- " + " | ".join(parts)

    def _day_key(self, s):
        d = normalize(s.get("day", ""))
        return DAYS.index(d) if d in DAYS else 99

    def _group_check(self, sessions, entities):
        group = entities.get("group")
        groups = sorted({str(s["group"]).upper() for s in sessions if s.get("group")})
        if group:
            sessions = [s for s in sessions if str(s.get("group", "")).upper() == str(group).upper()]
        elif len(groups) > 1:
            return _r("missing_info", "Pour quel groupe ? (" + ", ".join(groups) + ")",
                      ["group"]), sessions
        return None, sessions

    def _timetable(self, intent, entities):
        sessions = self._records("timetable")
        if not sessions:
            return _r("not_found", "Je n'ai aucun emploi du temps dans ma base.")
        day = normalize(entities.get("day", ""))
        if intent == "timetable_day" and not day:
            return _r("missing_info", "Pour quel jour ?", ["day"])
        err, sessions = self._group_check(sessions, entities)
        if err:
            return err
        if intent == "timetable_day":
            sessions = [s for s in sessions if normalize(s.get("day", "")) == day]
            if not sessions:
                return _r("not_found", f"Je n'ai aucune séance enregistrée pour {day}.")
            title = f"Emploi du temps du {day}"
        else:
            if not sessions:
                return _r("not_found", "Je n'ai aucune séance enregistrée pour ce groupe.")
            title = "Emploi du temps de la semaine"
        sessions = sorted(sessions, key=lambda s: (self._day_key(s), str(s.get("start", ""))))
        text = self._wrap(title + " :\n" + "\n".join(self._line(s) for s in sessions), "timetable")
        return _r("found", text, [], self._src("timetable"))

    def _timetable_room(self, entities):
        err, course = self._course_check(entities)
        if err:
            return err
        sessions = [s for s in self._records("timetable") if s.get("course") == course]
        if entities.get("day"):
            d = normalize(entities["day"])
            sessions = [s for s in sessions if normalize(s.get("day", "")) == d]
        if entities.get("group"):
            g = str(entities["group"]).upper()
            sessions = [s for s in sessions if str(s.get("group", "")).upper() == g]
        sessions = [s for s in sessions if s.get("room")]
        if not sessions:
            return _r("not_found", f"Je n'ai pas de salle enregistrée pour le cours {course}.")
        text = self._wrap(f"Salle(s) pour {course} :\n" +
                          "\n".join(self._line(s) for s in sessions), "timetable")
        return _r("found", text, [], self._src("timetable"))

    def _timetable_list(self, key, title, empty_msg):
        items = self._data["timetable"].get(key) or []
        if not items:
            return _r("not_found", empty_msg)
        lines = []
        for it in items:
            lines.append("- " + (it if isinstance(it, str) else
                                 " | ".join(str(v) for v in it.values() if _present(v))))
        return _r("found", self._wrap(f"{title} :\n" + "\n".join(lines), "timetable"),
                  [], self._src("timetable"))

    # ------------------------------------------------------------ registration
    def _registration(self, intent):
        value = self._data["registration"].get("items", {}).get(_REGISTRATION_KEYS[intent])
        if not _present(value):
            return _r("not_found", "Je n'ai pas cette information sur les inscriptions dans "
                                   "ma base. Merci de contacter le service de scolarité.")
        return _r("found", self._wrap(_fmt_value(value), "registration"),
                  [], self._src("registration"))
