import re

from app.chat.prompts import NO_CONTEXT_ANSWER, OFF_TOPIC_DEFLECTION, SYSTEM_PROMPT
from app.rag.generate import generate_answer
from app.rag.retrieve import Retriever
from app.utils.config import MAX_CONTEXT_LENGTH

OFF_TOPIC_PATTERNS = [
    r"(?i)(diagnostic|diagnos)",
    r"(?i)(prescription|médicament|traitement)",
    r"(?i)(conseil\s+médical|avis\s+médical)",
    r"(?i)(symptômes?\s+(de|du|des))",
]


def is_off_topic(query: str) -> bool:
    for pattern in OFF_TOPIC_PATTERNS:
        if re.search(pattern, query):
            return True
    return False


def build_grounded_response(query: str, retriever: Retriever, model: str) -> str:
    if is_off_topic(query):
        return OFF_TOPIC_DEFLECTION

    results = retriever.retrieve(query)

    if not results:
        return NO_CONTEXT_ANSWER

    return generate_answer(query, results, SYSTEM_PROMPT)
