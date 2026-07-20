import requests
import streamlit as st

from app.utils.config import MODEL_NAME, OLLAMA_BASE_URL


def get_ollama_models() -> list[str]:
    try:
        resp = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        resp.raise_for_status()
        data = resp.json()
        return [m["name"] for m in data.get("models", [])]
    except Exception:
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

        if st.button("Nouvelle conversation", use_container_width=True, type="primary"):
            from app.chat.session import new_conversation
            new_conversation()
            st.rerun()

        st.divider()

        # --- Historique ---
        from app.chat.session import list_conversations, load_conversation, delete_conversation

        conversations = list_conversations()

        if conversations:
            st.subheader("Historique")

            current_id = st.session_state.get("conversation_id")

            for conv in conversations:
                is_active = conv["id"] == current_id
                prefix = "▶ " if is_active else "  "

                col1, col2 = st.columns([5, 1])

                with col1:
                    if st.button(
                        f"{prefix}{conv['title']}",
                        key=f"conv_{conv['id']}",
                        use_container_width=True,
                        type="secondary" if not is_active else "primary",
                    ):
                        load_conversation(conv["id"])
                        st.rerun()

                with col2:
                    if st.button("🗑", key=f"del_{conv['id']}", help="Supprimer"):
                        delete_conversation(conv["id"])
                        st.rerun()

        st.divider()
        st.caption("Alimenté par Ollama + FAISS + RAG")
