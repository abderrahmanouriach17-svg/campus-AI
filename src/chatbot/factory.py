"""Construction du moteur du chatbot.

Deux modes :
  - "fake" : composants simulés (tests, développement avant livraison des modules)
  - "real" : vrais modules de l'équipe (IntentPredictor, extract_entities, KnowledgeBase)

Le mode se choisit par argument ou par la variable d'environnement CHATBOT_MODE.
Aucun repli silencieux : si le mode "real" est demandé et qu'un module manque,
on lève une erreur claire au lieu de basculer discrètement sur les fakes.
"""
import os
from pathlib import Path

from src.chatbot.engine import ChatbotEngine

PROJECT_ROOT = Path(__file__).resolve().parents[2]
VALID_MODES = ("fake", "real")


def build_engine(mode=None, models_dir=None, kb_dir=None, confidence_threshold=0.5):
    mode = (mode or os.getenv("CHATBOT_MODE", "fake")).strip().lower()
    if mode not in VALID_MODES:
        raise ValueError(f"Mode inconnu : {mode!r}. Modes valides : {VALID_MODES}")

    if mode == "fake":
        from src.chatbot.fakes import (
            FakePredictor, FakeKnowledgeBase, fake_extract_entities,
        )
        predictor = FakePredictor()
        extractor = fake_extract_entities
        kb = FakeKnowledgeBase()
    else:
        models_dir = str(models_dir or PROJECT_ROOT / "models")
        kb_dir = str(kb_dir or PROJECT_ROOT / "data" / "kb")
        try:
            from src.model.predict import IntentPredictor
            from src.kb.entities import extract_entities
            from src.kb.knowledge_base import KnowledgeBase
        except ImportError as exc:
            raise RuntimeError(
                "Mode 'real' impossible : module manquant "
                f"({exc}). Vérifiez que les branches de l'équipe sont fusionnées "
                "dans develop, ou utilisez CHATBOT_MODE=fake."
            ) from exc
        predictor = IntentPredictor(models_dir=models_dir)
        extractor = extract_entities
        kb = KnowledgeBase(data_dir=kb_dir)

    engine = ChatbotEngine(predictor, extractor, kb,
                           confidence_threshold=confidence_threshold)
    engine.mode = mode  # permet à l'interface d'afficher un bandeau "mode démo"
    if mode == "real":
        from src.chatbot.agent import wrap
        engine = wrap(engine)
    return engine