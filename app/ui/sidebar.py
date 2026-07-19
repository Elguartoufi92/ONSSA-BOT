import subprocess

import streamlit as st

from app.utils.config import MODEL_NAME


def get_ollama_models() -> list[str]:
    try:
        result = subprocess.run(
            ["ollama", "list"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode == 0:
            models = []
            for line in result.stdout.strip().split("\n")[1:]:
                name = line.split()[0] if line.split() else None
                if name:
                    models.append(name)
            return models
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    return []


def render_sidebar(retriever):
    with st.sidebar:
        st.header("ONSSA Chatbot")

        models = get_ollama_models()
        if models:
            selected = st.selectbox(
                "Modèle LLM",
                models,
                index=models.index(st.session_state.selected_model)
                if st.session_state.selected_model in models
                else 0,
            )
            st.session_state.selected_model = selected
        else:
            st.warning("Aucun modèle Ollama trouvé. Lancez `ollama pull llama3.1:8b`")
            st.session_state.selected_model = MODEL_NAME

        st.divider()

        if retriever.is_loaded:
            st.metric("Documents indexés", retriever.doc_count)
        else:
            st.metric("Documents indexés", "Non disponible")

        st.divider()

        if st.button("Nouvelle conversation", use_container_width=True):
            from app.chat.session import clear_messages
            clear_messages()
            st.rerun()

        st.divider()
        st.caption("Alimenté par Ollama + FAISS + RAG")
