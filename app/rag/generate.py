import requests

from app.utils.config import MAX_CONTEXT_LENGTH, MODEL_NAME, OLLAMA_BASE_URL

GREETING_SYSTEM_PROMPT = (
    "Tu es l'assistant virtuel de l'ONSSA (Office National de Sécurité Sanitaire des Produits Alimentaires). "
    "Réponds de manière amicale et brève en français. "
    "Si l'utilisateur te pose une question sur les services de l'ONSSA, redirige-le vers les fonctionnalités du chatbot."
)


def generate_answer(query: str, context_chunks: list[dict], system_prompt: str, model: str = None) -> str:
    context_parts = []
    total_length = 0

    for chunk in context_chunks:
        text = chunk["text"]
        if total_length + len(text) > MAX_CONTEXT_LENGTH:
            remaining = MAX_CONTEXT_LENGTH - total_length
            if remaining > 100:
                text = text[:remaining] + "..."
                context_parts.append(text)
            break
        context_parts.append(text)
        total_length += len(text)

    context = "\n---\n".join(context_parts)

    user_message = f"""Contexte de la page ONSSA:
---
{context}
---

Question: {query}

Réponds en français en te basant uniquement sur le contexte ci-dessus."""

    payload = {
        "model": model or MODEL_NAME,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        "stream": False,
    }

    try:
        resp = requests.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json=payload,
            timeout=300,
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get("message", {}).get("content", "")
    except requests.ConnectionError:
        return "Erreur: Impossible de se connecter à Ollama. Veuillez démarrer Ollama."
    except requests.Timeout:
        return "Erreur: La requête a expiré. Le modèle met trop de temps à répondre."
    except Exception as e:
        return f"Erreur lors de la génération: {str(e)}"


def generate_greeting(query: str, model: str = None) -> str:
    payload = {
        "model": model or MODEL_NAME,
        "messages": [
            {"role": "system", "content": GREETING_SYSTEM_PROMPT},
            {"role": "user", "content": query},
        ],
        "stream": False,
    }

    try:
        resp = requests.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json=payload,
            timeout=300,
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get("message", {}).get("content", "")
    except requests.ConnectionError:
        return "Erreur: Impossible de se connecter à Ollama."
    except requests.Timeout:
        return "Erreur: Le modèle met trop de temps à répondre."
    except Exception as e:
        return f"Erreur: {str(e)}"
