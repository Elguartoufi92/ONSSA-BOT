# Internship Assignment: Data & AI
**Alphastra — The Art of Making Intelligent Systems**

## Project Overview
Build a Customer Assistance Chatbot for the ONSSA Website using **Streamlit**, **Ollama**, and **Retrieval-Augmented Generation (RAG)**.

The application allows website visitors to ask questions related to the official ONSSA website: [https://www.onssa.gov.ma/](https://www.onssa.gov.ma/).
The chatbot should help users find ONSSA information about missions, services, regulations, e-services, contacts, and public procedures. It must answer using website-grounded information.

---

## Requirements

### 1. Website Content Scope
* The chatbot must answer based **only** on ONSSA website content.
* At minimum, candidates should include: ONSSA missions, organization, and general information.

### 2. Chatbot Features
Visitors should be able to:
* Ask natural-language questions about ONSSA website content.
* Receive clear answers in **French by default**.
* Ask follow-up questions in the same Streamlit session.

### 3. Knowledge Base Rules
The candidate must build a reusable knowledge base from ONSSA website pages. Each indexed document chunk must:
* Contain cleaned website text.
* Be searchable through a vector database.
* *Note: The candidate may use web scraping or manual page collection.*

### 4. Answer Rules
Each chatbot answer must:
* Use retrieved ONSSA content before calling the LLM.
* Avoid giving legal, medical, veterinary, or sanitary advice beyond published ONSSA content.

### 5. Streamlit Application
The Streamlit interface should include:
* Chat input and conversation history.
* Sidebar with model name, number of indexed documents, and a reset button.

### 6. Ollama and Retrieval Flow
* The chatbot must run with Ollama and an open-source local LLM.
* For each question, the system should embed the query, retrieve the most relevant ONSSA chunks, pass them to the LLM, generate a grounded answer, and display the answer.
* The core solution must **not** require a paid LLM API key.

---

## Technical Requirements
* Python
* Streamlit application
* Ollama with an open-source LLM
* RAG pipeline with **FAISS** vector database
* Embeddings using `sentence-transformers` or an Ollama embedding model
* Data ingestion/indexing script for ONSSA website content
* Clean project structure
* Environment variable documentation
* No paid LLM API required for the main solution
* *Candidates may use LangChain or LlamaIndex with a naive RAG architecture.*

---

## Deliverables
* Source code in a GitHub repository
* `README.md` with setup and run instructions
* Streamlit application code
* ONSSA data ingestion/indexing script
* List of ONSSA pages indexed
* Project documentation
* Sample questions with expected behavior
* Brief explanation of architectural decisions
* Screenshots or a short demo video of the working application

---
*You may use AI tools during development, but you should be able to explain and justify all implementation decisions.*
