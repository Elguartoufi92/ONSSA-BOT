import json
import uuid
from datetime import datetime
from pathlib import Path

import streamlit as st

from app.utils.config import CONVERSATIONS_DIR, MODEL_NAME

CONVERSATIONS_DIR.mkdir(parents=True, exist_ok=True)


def init_session():
    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "selected_model" not in st.session_state:
        st.session_state.selected_model = MODEL_NAME

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    if "conversation_id" not in st.session_state:
        st.session_state.conversation_id = None

    if "conversation_title" not in st.session_state:
        st.session_state.conversation_title = ""


def add_message(role: str, content: str):
    st.session_state.messages.append({"role": role, "content": content})


def get_messages() -> list[dict]:
    return st.session_state.messages


def clear_messages():
    st.session_state.messages = []
    st.session_state.chat_history = []
    st.session_state.conversation_id = None
    st.session_state.conversation_title = ""


def set_model(model_name: str):
    st.session_state.selected_model = model_name


def get_model() -> str:
    return st.session_state.selected_model


def _conversation_path(conversation_id: str) -> Path:
    return CONVERSATIONS_DIR / f"{conversation_id}.json"


def new_conversation():
    st.session_state.conversation_id = str(uuid.uuid4())[:8]
    st.session_state.messages = []
    st.session_state.chat_history = []
    st.session_state.conversation_title = ""


def auto_title(first_message: str) -> str:
    title = first_message.strip()
    if len(title) > 60:
        title = title[:57] + "..."
    return title


def save_conversation():
    cid = st.session_state.get("conversation_id")
    if not cid or not st.session_state.messages:
        return

    if not st.session_state.conversation_title:
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                st.session_state.conversation_title = auto_title(msg["content"])
                break

    data = {
        "id": cid,
        "title": st.session_state.conversation_title,
        "model": st.session_state.get("selected_model", MODEL_NAME),
        "created_at": datetime.now().isoformat(),
        "messages": st.session_state.messages,
    }

    path = _conversation_path(cid)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def list_conversations() -> list[dict]:
    conversations = []
    for path in sorted(CONVERSATIONS_DIR.glob("*.json"), reverse=True):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            conversations.append({
                "id": data["id"],
                "title": data.get("title", "Sans titre"),
                "model": data.get("model", ""),
                "created_at": data.get("created_at", ""),
                "message_count": len(data.get("messages", [])),
            })
        except (json.JSONDecodeError, KeyError):
            continue
    return conversations


def load_conversation(conversation_id: str) -> bool:
    path = _conversation_path(conversation_id)
    if not path.exists():
        return False

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        st.session_state.conversation_id = data["id"]
        st.session_state.conversation_title = data.get("title", "")
        st.session_state.messages = data.get("messages", [])
        st.session_state.chat_history = []
        st.session_state.selected_model = data.get("model", MODEL_NAME)
        return True
    except (json.JSONDecodeError, KeyError):
        return False


def delete_conversation(conversation_id: str):
    path = _conversation_path(conversation_id)
    if path.exists():
        path.unlink()
    if st.session_state.get("conversation_id") == conversation_id:
        clear_messages()
