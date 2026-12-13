"""Augmentations prudentes, à appliquer au TRAIN uniquement."""
import random

from src.nlp.preprocess import normalize, tokenize

# Seuls les articles sont supprimables : jamais les mots interrogatifs ni les négations.
_ARTICLES = {"le", "la", "les", "un", "une", "des", "du", "l"}


def _variants(text, intent, general_intents):
    tokens = tokenize(text)
    out = [" ".join(tokens[:i] + tokens[i + 1:])
           for i, t in enumerate(tokens) if t in _ARTICLES]
    # Pas de formule de politesse sur greeting/thanks/... : elle brouillerait ces intentions.
    if tokens and intent not in general_intents:
        base = " ".join(tokens)
        out += [f"{base} svp", f"{base} s il vous plait"]
    return out


def augment(texts, intents, n=1, seed=42,
            general_intents=("greeting", "goodbye", "thanks", "help")):
    """Renvoie (texts, intents) : les originaux, puis au plus n variantes nouvelles par texte."""
    rng = random.Random(seed)
    texts, intents = list(texts), list(intents)
    new_texts, new_intents = texts[:], intents[:]
    seen = {normalize(t) for t in texts}
    for text, intent in zip(texts, intents):
        candidates = [v for v in _variants(text, intent, general_intents) if v and v not in seen]
        for variant in rng.sample(candidates, min(n, len(candidates))):
            seen.add(variant)
            new_texts.append(variant)
            new_intents.append(intent)
    return new_texts, new_intents
