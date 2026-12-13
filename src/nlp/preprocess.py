"""Prétraitement commun à l'entraînement et à l'inférence."""
import re
import unicodedata

# Suites de lettres et de chiffres : ponctuation, apostrophes, tirets et "_" séparent.
_TOKEN = re.compile(r"[^\W_]+")


def normalize(text):
    """Minuscules, sans accents ni ponctuation, mots séparés par un espace."""
    if text is None:
        return ""
    if not isinstance(text, str):
        raise TypeError(f"Texte attendu (str), reçu {type(text).__name__}")
    # NFKD détache les accents de leur lettre ; "œ" n'est pas décomposé par Unicode.
    text = unicodedata.normalize("NFKD", text.casefold().replace("œ", "oe"))
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join(_TOKEN.findall(text))


def tokenize(text):
    """Liste des tokens ; [] si le texte est vide ou sans lettre ni chiffre."""
    return normalize(text).split()
