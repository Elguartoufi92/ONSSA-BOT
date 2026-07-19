# ONSSA Chatbot Folder Plan

This project should stay small, readable, and easy to rebuild. The structure below separates data ingestion, indexing, chat logic, and the Streamlit UI so each part can evolve independently.

## Proposed Folder Structure

```text
ONSSA BOT/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── chat/
│   │   ├── __init__.py
│   │   ├── prompts.py
│   │   ├── session.py
│   │   └── response.py
│   ├── rag/
│   │   ├── __init__.py
│   │   ├── retrieve.py
│   │   └── generate.py
│   ├── ui/
│   │   ├── __init__.py
│   │   └── sidebar.py
│   └── utils/
│       ├── __init__.py
│       └── config.py
├── data/
│   ├── raw/
│   ├── processed/
│   ├── chunks/
│   └── indexed_pages.md
├── index/
│   ├── faiss_index/
│   └── metadata.json
├── scripts/
│   ├── scrape_onssa.py
│   ├── clean_text.py
│   ├── build_index.py
│   └── validate_index.py
├── docs/
│   ├── architecture.md
│   ├── setup.md
│   ├── sample_questions.md
│   └── screenshots.md
├── tests/
│   ├── test_clean_text.py
│   ├── test_retrieval.py
│   └── test_prompt_rules.py
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
└── folder_plan.md
```

## Purpose Of Each Area

### `app/`
Holds the Streamlit application and runtime logic. The `__init__.py` at this level is required so Python treats `app` as a package when running `streamlit run app/main.py`.

### `app/chat/`
Contains prompt templates, answer-building logic, and session state management for conversation history.

### `app/rag/`
Contains retrieval and generation code for the RAG pipeline.

### `app/ui/`
Contains UI helpers for the sidebar and reusable Streamlit components.

### `app/utils/`
Contains configuration loading, environment helpers, and shared utility functions.

### `data/`
Stores scraped content, cleaned text, chunks, and the list of ONSSA pages that were indexed.

- `raw/`: Original scraped HTML or text from ONSSA pages.
- `processed/`: Cleaned text after noise removal (menus, footers, repeated boilerplate).
- `chunks/`: Final split chunks ready for embedding — each chunk is a small text segment with source metadata.
- `indexed_pages.md`: Human-readable list of all ONSSA URLs included in the knowledge base.

### `index/`
Stores the FAISS index and metadata needed to map embeddings back to source chunks.

### `scripts/`
Keeps one-off and repeatable pipeline scripts outside the app runtime.

### `docs/`
Contains project documentation and deliverables required by the assignment.

### `tests/`
Contains small checks for cleaning, retrieval, and grounding rules.

## File Plan

### Application files
- `app/__init__.py`: Makes `app` a Python package for Streamlit imports.
- `app/main.py`: Streamlit entry point. Initializes session state, loads index, and orchestrates the chat loop.
- `app/chat/prompts.py`: French default system prompt and answer constraints.
- `app/chat/session.py`: Manages `st.session_state` for conversation history, loaded index reference, and selected model. Ensures follow-up questions work within the same Streamlit session.
- `app/chat/response.py`: Grounded response assembly. Includes a content filter that blocks answers drifting into legal, medical, veterinary, or sanitary advice beyond published ONSSA content.
- `app/rag/retrieve.py`: Query embedding and FAISS lookup.
- `app/rag/generate.py`: Ollama call and answer formatting.
- `app/ui/sidebar.py`: Sidebar with model name display, available model selector (lists locally downloaded Ollama models), indexed document count, and reset button.
- `app/utils/config.py`: Environment variable loading and defaults (OLLAMA_BASE_URL, MODEL_NAME, INDEX_PATH, etc.).

### Data pipeline files
- `scripts/scrape_onssa.py`: Download or collect ONSSA pages.
- `scripts/clean_text.py`: Remove noise, menus, and repeated boilerplate.
- `scripts/build_index.py`: Chunk text, create embeddings, and write FAISS files.
- `scripts/validate_index.py`: Sanity-check that documents and vectors align.

### Documentation files
- `README.md`: Setup, run, and model instructions.
- `docs/architecture.md`: High-level architecture explanation.
- `docs/setup.md`: Environment setup and run commands.
- `docs/sample_questions.md`: Example questions and expected behavior.
- `docs/screenshots.md`: Screenshot list or demo notes.
- `data/indexed_pages.md`: List of ONSSA pages included in the knowledge base.

## Execution Order

1. Create the ingestion script and page list.
2. Clean and chunk the website content.
3. Build the FAISS index and metadata.
4. Wire retrieval to Ollama generation.
5. Build the Streamlit interface.
6. Add documentation and sample questions.
7. Validate with a few grounded test queries.

## Error Handling Strategy

- **Ollama not running**: `app/rag/generate.py` catches connection errors and displays a clear Streamlit warning telling the user to start Ollama.
- **Scraping failure**: `scripts/scrape_onssa.py` logs failed URLs and continues with the rest. A summary is printed at the end.
- **Empty retrieval results**: `app/chat/response.py` returns a fallback message in French ("Je ne trouve pas d'information pertinente sur le site ONSSA pour cette question.") instead of sending noise to the LLM.
- **Index not built**: `app/main.py` checks for `index/faiss_index/` at startup. If missing, it shows a setup message directing the user to run `scripts/build_index.py`.
- **Model not downloaded**: The sidebar queries `ollama list` and shows only available models. If none are available, a warning is displayed.

## Content Grounding Rules

The chatbot must never answer beyond what the ONSSA website publishes. `app/chat/response.py` enforces this by:

1. Always injecting retrieved chunks into the prompt context.
2. Adding a system instruction that says: "Answer ONLY using the provided context. If the context does not contain the answer, say so clearly in French."
3. Rejecting prompts that ask for veterinary diagnoses, legal interpretations, or medical advice — returning a polite deflection in French directing the user to official ONSSA channels.

## Model Selection

The sidebar (`app/ui/sidebar.py`) runs `ollama list` to fetch locally available models. The user picks from a dropdown. The selected model name is stored in `st.session_state` and passed to `app/rag/generate.py` for each query. A default model (e.g., `llama3.1:8b`) is set in `.env.example` as a fallback.

## `.gitignore`

```gitignore
data/raw/
data/processed/
data/chunks/
index/faiss_index/
index/metadata.json
__pycache__/
*.pyc
.env
.venv/
venv/
```

## Minimal Version First

If the goal is to ship quickly, the first working version can be reduced to:

```text
app/main.py
app/rag/retrieve.py
scripts/scrape_onssa.py
scripts/build_index.py
data/indexed_pages.md
README.md
```

Then the rest can be added without changing the core design.