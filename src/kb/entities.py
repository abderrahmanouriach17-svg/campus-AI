"""Extraction d'entités (contrat : docs/CONTRACT.md, section 5).

    from src.kb.entities import extract_entities
    extract_entities("Quand est l'examen final de SGBD lundi ?")
    # -> {"course": "SGBD", "day": "lundi", "exam_type": "examen_final"}

Clés possibles (absentes si non trouvées) : course, day, date, group, exam_type.
Si rien n'est trouvé : {} (jamais None).

Les noms de cours viennent de data/kb/courses.json (aucun nom inventé).
Sans catalogue, un motif du type « cours de X » / « examen de X » est utilisé.
"""
import json
import re
import unicodedata
from datetime import date as _date, timedelta
from pathlib import Path

from src.nlp.preprocess import normalize

DEFAULT_KB_DIR = Path(__file__).resolve().parents[2] / "data" / "kb"

DAYS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]

# Alias (texte normalisé) -> valeur canonique. Les plus longs sont testés d'abord.
EXAM_TYPES = {
    "controle continu": "controle_continu",
    "cc": "controle_continu",
    "examen final": "examen_final",
    "exam final": "examen_final",
    "examen de fin de semestre": "examen_final",
    "rattrapage": "rattrapage",
    "session de rattrapage": "rattrapage",
    "partiel": "partiel",
    "devoir surveille": "devoir_surveille",
    "ds": "devoir_surveille",
    "controle": "controle",
    "tp": "tp",
    "oral": "oral",
    "soutenance": "oral",
    "projet": "projet",
}

MONTHS = {
    "janvier": 1, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6,
    "juillet": 7, "aout": 8, "septembre": 9, "octobre": 10, "novembre": 11,
    "decembre": 12,
}

# Mots qui arrêtent la capture d'un nom de cours (motif de repli).
_STOP = {
    "quand", "ou", "est", "a", "le", "la", "les", "pour", "je", "et", "en",
    "du", "de", "des", "d", "l", "qui", "quel", "quelle", "quels", "quelles",
    "combien", "comment", "svp", "stp", "demain", "aujourd", "hui", "hier",
    "fin", "semestre", "annee", "session", "prochain", "prochaine", "cette",
    "ce", "cet", "ma", "mon", "mes", "groupe", "au", "aux", "sur", "avec",
    "il", "elle", "y", "faut", "dois", "peut", "puis", "se", "passe",
} | set(DAYS) | set(MONTHS)

_COURSE_PATTERN = re.compile(
    r"\b(?:cours|module|matiere|examen|exam|controle|partiel|rattrapage|"
    r"tp|td|prof|professeur|enseignant|credits?|ects|programme|contenu|"
    r"ressources?|note|notes|resultats?)(?: [a-z]+){0,2}? "
    r"(?:de la |de l |de |d |du |des |en |sur )"
    r"([a-z0-9]+(?: [a-z0-9]+){0,2})"
)

_GROUP_PATTERNS = [
    re.compile(r"\bgroupe\s+([a-z]\d{1,2}|\d{1,2}[a-z]?|[a-z])\b"),
    re.compile(r"\bg(\d{1,2}[a-z]?)\b"),
]

_RE_DMY = re.compile(r"\b(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{4})\b")
_RE_ISO = re.compile(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b")
_RE_DM = re.compile(r"\b(\d{1,2})/(\d{1,2})\b")

_catalog_cache = {}


def _light(text):
    """Minuscules sans accents, ponctuation conservée (pour les dates)."""
    text = unicodedata.normalize("NFKD", text.casefold())
    return "".join(c for c in text if not unicodedata.combining(c))


def canonical_exam_type(value):
    """Valeur canonique d'un type d'examen (ou None). Utilisé aussi par la KB."""
    norm = normalize(value or "")
    if not norm:
        return None
    if norm in EXAM_TYPES:
        return EXAM_TYPES[norm]
    if norm in EXAM_TYPES.values():
        return norm
    return norm.replace(" ", "_")


def load_course_names(kb_dir=None):
    """Noms et alias de cours lus dans courses.json -> [(alias_normalisé, nom)]."""
    path = Path(kb_dir or DEFAULT_KB_DIR) / "courses.json"
    if not path.exists():
        return []
    key = (str(path), path.stat().st_mtime)
    if key in _catalog_cache:
        return _catalog_cache[key]
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    pairs = []
    for rec in data.get("records", []):
        name = rec.get("name")
        if not name:
            continue
        for alias in [name, *rec.get("aliases", [])]:
            n = normalize(alias)
            if n:
                pairs.append((n, name))
    _catalog_cache[key] = pairs
    return pairs


def _find_course(norm_text, course_names):
    pairs = []
    for item in course_names:
        if isinstance(item, tuple):
            pairs.append((normalize(item[0]), item[1]))
        else:
            pairs.append((normalize(item), item))
    for alias, name in sorted(pairs, key=lambda p: -len(p[0])):
        if alias and re.search(rf"(?<![a-z0-9]){re.escape(alias)}(?![a-z0-9])", norm_text):
            return name
    return None


def _fallback_course(norm_text):
    for m in _COURSE_PATTERN.finditer(norm_text):
        words = []
        for w in m.group(1).split():
            if w in _STOP:
                break
            words.append(w)
        candidate = " ".join(words)
        if candidate and candidate not in EXAM_TYPES and candidate not in ("tp", "td"):
            return candidate
    return None


def _find_exam_type(norm_text):
    for alias in sorted(EXAM_TYPES, key=len, reverse=True):
        if re.search(rf"(?<![a-z0-9]){re.escape(alias)}(?![a-z0-9])", norm_text):
            return EXAM_TYPES[alias]
    return None


def _safe_iso(y, m, d):
    try:
        return _date(int(y), int(m), int(d)).isoformat()
    except ValueError:
        return None


def _find_date(norm_text, today):
    m = _RE_ISO.search(norm_text)
    if m:
        return _safe_iso(*m.groups())
    m = _RE_DMY.search(norm_text)
    if m:
        d, mo, y = m.groups()
        return _safe_iso(y, mo, d)
    month_names = "|".join(MONTHS)
    m = re.search(rf"\b(\d{{1,2}})(?:er)?\s+({month_names})(?:\s+(\d{{4}}))?\b", norm_text)
    if m:
        d, mo, y = m.groups()
        if y:
            return _safe_iso(y, MONTHS[mo], d)
        return f"{int(d):02d}/{MONTHS[mo]:02d}"
    m = _RE_DM.search(norm_text)
    if m:
        d, mo = m.groups()
        if 1 <= int(d) <= 31 and 1 <= int(mo) <= 12:
            return f"{int(d):02d}/{int(mo):02d}"
    if re.search(r"\bapres[ -]demain\b", norm_text):
        return (today + timedelta(days=2)).isoformat()
    if re.search(r"\bdemain\b", norm_text):
        return (today + timedelta(days=1)).isoformat()
    if re.search(r"\baujourd'?\s?hui\b", norm_text):
        return today.isoformat()
    return None


def _find_group(norm_text):
    for pattern in _GROUP_PATTERNS:
        m = pattern.search(norm_text)
        if m:
            return m.group(1).upper()
    return None


def extract_entities(text, course_names=None, today=None):
    """Extrait course, day, date, group, exam_type de `text`.

    course_names : liste de noms (ou de couples (alias, nom)) ; par défaut,
                   ceux de data/kb/courses.json.
    today        : date de référence pour « demain » (tests).
    Retourne toujours un dict (vide si rien n'est trouvé).
    """
    if not isinstance(text, str) or not text.strip():
        return {}
    norm = normalize(text)
    if not norm:
        return {}
    entities = {}

    names = course_names if course_names is not None else load_course_names()
    course = _find_course(norm, names) or _fallback_course(norm)
    if course:
        entities["course"] = course

    for day in DAYS:
        if re.search(rf"\b{day}\b", norm):
            entities["day"] = day
            break

    found_date = _find_date(_light(text), today or _date.today())
    if found_date:
        entities["date"] = found_date

    group = _find_group(norm)
    if group:
        entities["group"] = group

    exam_type = _find_exam_type(norm)
    if exam_type:
        entities["exam_type"] = exam_type

    return entities
