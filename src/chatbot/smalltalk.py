"""Réponses aux messages courts (salutations, politesse), en FR, EN et darija."""
from src.nlp.preprocess import normalize

_TOPICS_FR = "les cours, les examens, l'emploi du temps et les inscriptions"

# (intention, phrases reconnues, réponse) : le message ENTIER doit correspondre
_RULES = [
    ("greeting", ["hi", "hello", "hey", "hi there", "hello there", "good morning",
                  "good evening"],
     "Hello! I can help you with courses, exams, the timetable and registration. "
     "What would you like to know?"),
    ("greeting", ["salut", "bonjour", "bonsoir", "coucou", "slt", "bjr"],
     f"Bonjour ! Je peux vous aider sur {_TOPICS_FR}. Que voulez-vous savoir ?"),
    ("greeting", ["salam", "salam alaikom", "salam alaykoum", "labas", "cv labas"],
     f"Wa alaykoum salam ! Je peux vous aider sur {_TOPICS_FR}."),
    ("greeting", ["how are you", "how r u", "what s up"],
     "I'm doing well, thank you! How can I help with your studies?"),
    ("greeting", ["ca va", "cv", "comment ca va", "comment allez vous", "comment vas tu"],
     "Ça va très bien, merci ! Comment puis-je vous aider dans vos études ?"),
    ("help", ["who are you", "what are you", "what can you do", "help"],
     "I'm CampusAI, a student assistant. Ask me about courses, exams, "
     "the timetable or registration."),
    ("help", ["qui es tu", "qui etes vous", "tu es qui", "tu fais quoi", "aide"],
     f"Je suis CampusAI, un assistant pour les étudiants. Posez-moi vos questions sur {_TOPICS_FR}."),
    ("thanks", ["thanks", "thank you", "thx"], "You're welcome!"),
    ("thanks", ["merci", "merci beaucoup", "chokran", "shukran"], "Avec plaisir !"),
    ("goodbye", ["bye", "goodbye", "see you"], "Goodbye, and good luck with your studies!"),
    ("goodbye", ["au revoir", "a bientot", "bslama", "beslama"],
     "Au revoir et bonne continuation !"),
]

_LOOKUP = {phrase: (intent, reply) for intent, phrases, reply in _RULES for phrase in phrases}


def smalltalk(message):
    """-> (intention, réponse) ou None si ce n'est pas un message de politesse."""
    return _LOOKUP.get(normalize(message))
