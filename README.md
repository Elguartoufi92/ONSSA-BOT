# ONSSA Assistant Chatbot

Assistant virtuel pour le site de l'ONSSA (Office National de Sécurité Sanitaire des Produits Alimentaires) du Maroc.

## Fonctionnalités

- Répond aux questions sur l'ONSSA en se basant uniquement sur le contenu du site officiel
- Réponses en français par défaut
- Suivi de conversation dans la même session
- Sélection du modèle LLM via la barre latérale
- Affichage du nombre de documents indexés
- Bouton de réinitialisation de la conversation

## Prérequis

- Python 3.10+
- Ollama installé (https://ollama.com)
- Un modèle LLM téléchargé via Ollama

## Installation

```bash
# 1. Cloner le dépôt
git clone <url-du-depot>
cd ONSSA\ BOT

# 2. Créer l'environnement virtuel
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Télécharger un modèle Ollama
ollama pull llama3.1:8b

# 5. Configurer les variables d'environnement
copy .env.example .env
```

## Construction de l'index

```bash
# 1. Scraper le site ONSSA
python scripts/scrape_onssa.py

# 2. Nettoyer et découper le texte
python scripts/clean_text.py

# 3. Construire l'index FAISS
python scripts/build_index.py

# 4. Valider l'index
python scripts/validate_index.py
```

## Lancement

```bash
streamlit run app/main.py
```

## Structure du projet

```
ONSSA BOT/
├── app/                    # Application Streamlit
│   ├── main.py            # Point d'entrée
│   ├── chat/              # Logique de conversation
│   ├── rag/               # Pipeline RAG (retrieval + generation)
│   ├── ui/                # Composants interface
│   └── utils/             # Configuration
├── scripts/               # Scripts d'ingestion de données
├── data/                  # Données brutes et traitées
├── index/                 # Index FAISS
├── docs/                  # Documentation
└── tests/                 # Tests
```

## Variables d'environnement

| Variable | Description | Défaut |
|---|---|---|
| `OLLAMA_BASE_URL` | URL du serveur Ollama | `http://localhost:11434` |
| `MODEL_NAME` | Modèle LLM à utiliser | `llama3.1:8b` |
| `EMBEDDING_MODEL` | Modèle d'embeddings | `sentence-transformers/all-MiniLM-L6-v2` |
| `INDEX_PATH` | Chemin vers l'index FAISS | `index/faiss_index` |
| `METADATA_PATH` | Chemin vers les métadonnées | `index/metadata.json` |

## Captures d'écran

### Vue d'ensemble
![Chat Overview](docs/screenshots/chat_overview.png)

### Barre latérale
![Sidebar Features](docs/screenshots/sidebar_features.png)

### Exemple de question/réponse
![Question Answer](docs/screenshots/question_answer.png)

### Historique des conversations
![Conversation History](docs/screenshots/conversation_history.png)

### Off-topic question deflection
![Off-topic Detection](docs/screenshots/off_topic_deflection.png)

## Livrables

| # | Livrable | Fichier |
|---|---|---|
| 1 | Code source (GitHub) | `github.com/...` (commit `9ba650a`) |
| 2 | README avec instructions d'installation | `README.md` |
| 3 | Application Streamlit | `app/` (main.py, chat/, rag/, ui/, utils/) |
| 4 | Scripts d'ingestion et indexation | `scripts/` (scrape_onssa.py, clean_text.py, build_index.py, validate_index.py) |
| 5 | Liste des pages ONSSA indexées | `data/indexed_pages.md` (66 pages) |
| 6 | Documentation projet | `docs/architecture.md` + `docs/documentation.md` |
| 7 | Questions d'exemple avec comportement attendu | `docs/sample_questions.md` (15 questions) |
| 8 | Explication des choix architecturaux | `docs/architecture.md` |
| 9 | Captures d'écran de l'application | `docs/screenshots/` (4 captures) |

