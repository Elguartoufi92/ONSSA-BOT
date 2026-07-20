import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st

st.set_page_config(page_title="ONSSA Assistant", page_icon="🇲🇦", layout="wide")

from app.chat.response import build_grounded_response
from app.chat.session import (
    add_message,
    get_messages,
    init_session,
    new_conversation,
    save_conversation,
)
from app.rag.retrieve import Retriever
from app.ui.sidebar import render_sidebar


@st.cache_resource
def load_retriever():
    r = Retriever()
    r.load()
    return r


def main():
    init_session()
    retriever = load_retriever()
    render_sidebar(retriever)

    st.title("🇲🇦 Assistant ONSSA")
    st.caption("Posez vos questions sur l'ONSSA — réponses basées sur le site officiel")

    if not retriever.is_loaded:
        st.error(
            "Index non trouvé. Veuillez d'abord exécuter les scripts de construction:\n\n"
            "```bash\n"
            "python scripts/scrape_onssa.py\n"
            "python scripts/clean_text.py\n"
            "python scripts/build_index.py\n"
            "```"
        )
        return

    messages = get_messages()
    for msg in messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if query := st.chat_input("Posez votre question sur l'ONSSA..."):
        if not st.session_state.get("conversation_id"):
            new_conversation()

        add_message("user", query)
        with st.chat_message("user"):
            st.markdown(query)

        with st.chat_message("assistant"):
            with st.spinner("Recherche en cours..."):
                answer = build_grounded_response(
                    query, retriever, st.session_state.selected_model
                )
            st.markdown(answer)

        add_message("assistant", answer)
        save_conversation()


if __name__ == "__main__":
    main()
else:
    main()
