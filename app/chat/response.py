import re

from app.chat.prompts import NO_CONTEXT_ANSWER, OFF_TOPIC_DEFLECTION, SYSTEM_PROMPT
from app.rag.generate import generate_answer, generate_greeting
from app.rag.retrieve import Retriever
from app.utils.config import MAX_CONTEXT_LENGTH

OFF_TOPIC_PATTERNS = [
    r"(?i)(diagnostic|diagnos)",
    r"(?i)(prescription|médicament|traitement)",
    r"(?i)(conseil\s+médical|avis\s+médical)",
    r"(?i)(symptômes?\s+(de|du|des))",
]

GREETING_PATTERNS = [
    r"(?i)^(bonjour|bonsoir|salut|hey|hello|coucou|yo|bonne\s+journée|bonne\s+soirée)\s*[!.?\s]*$",
    r"(?i)^(merci|merci\s+beaucoup|merci\s+bien|thanks?|ok|d'accord|super|parfait|excellent)\s*[!.?\s]*$",
    r"(?i)^(au\s+revoir|à\s+bientôt|à\s+plus|bye|ciao|adieu|tchao|à\s+la\s+prochaine)\s*[!.?\s]*$",
    r"(?i)^(ça\s+va|comment\s+ça\s+va|comment\s+allez[- ]vous|comment\s+tu\s+vas)\s*[!.?\s]*$",
    r"(?i)^(oui|non|peut[- ]être|exactement|tout[- ]à[- ]fait|bien\s+sûr)\s*[!.?\s]*$",
]


def detect_greeting(query: str) -> bool:
    for pattern in GREETING_PATTERNS:
        if re.search(pattern, query.strip()):
            return True
    return False


def is_off_topic(query: str) -> bool:
    for pattern in OFF_TOPIC_PATTERNS:
        if re.search(pattern, query):
            return True
    return False


def build_grounded_response(query: str, retriever: Retriever, model: str) -> str:
    if detect_greeting(query):
        return generate_greeting(query, model=model)

    if is_off_topic(query):
        return OFF_TOPIC_DEFLECTION

    results = retriever.retrieve(query)

    if not results:
        return NO_CONTEXT_ANSWER

    return generate_answer(query, results, SYSTEM_PROMPT, model=model)
