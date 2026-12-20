import pytest

from src.nlp.preprocess import normalize, tokenize


def test_casse_accents_ponctuation():
    assert tokenize("  Où est l'EXAMEN d’Électronique ?! ") == [
        "ou", "est", "l", "examen", "d", "electronique"]


def test_avec_et_sans_accents_identiques():
    assert normalize("Réinscription à la fac") == normalize("reinscription a la fac")


def test_tirets_chiffres_oe():
    assert tokenize("Y a-t-il un chef-d'œuvre au S3 ?") == [
        "y", "a", "t", "il", "un", "chef", "d", "oeuvre", "au", "s3"]


@pytest.mark.parametrize("texte", [None, "", "   ", "?!...", "🙂", "___"])
def test_sequences_vides(texte):
    assert tokenize(texte) == []


def test_type_invalide():
    with pytest.raises(TypeError):
        tokenize(float("nan"))


def test_idempotent():
    once = normalize("Quels documents faut-il pour l'inscription ?")
    assert normalize(once) == once
