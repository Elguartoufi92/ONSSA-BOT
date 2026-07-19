import streamlit as st

from app.utils.config import MODEL_NAME


def init_session():
    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "selected_model" not in st.session_state:
        st.session_state.selected_model = MODEL_NAME

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []


def add_message(role: str, content: str):
    st.session_state.messages.append({"role": role, "content": content})


def get_messages() -> list[dict]:
    return st.session_state.messages


def clear_messages():
    st.session_state.messages = []
    st.session_state.chat_history = []


def set_model(model_name: str):
    st.session_state.selected_model = model_name


def get_model() -> str:
    return st.session_state.selected_model
