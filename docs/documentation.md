# Guide d'installation

## Prérequis

### Python 3.10+
Vérifier l'installation:
```bash
python --version
```

### Ollama
1. Télécharger depuis https://ollama.com
2. Installer et démarrer Ollama
3. Télécharger un modèle:
```bash
ollama pull llama3.1:8b
```

### Git
```bash
git --version
```

## Installation du projet

### 1. Cloner le dépôt
```bash
git clone <url-du-depot>
cd ONSSA\ BOT
```

### 2. Environnement virtuel
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Dépendances
```bash
pip install -r requirements.txt
```

### 4. Configuration
```bash
copy .env.example .env
```

Modifier `.env` si nécessaire:
- `OLLAMA_BASE_URL`: URL du serveur Ollama (défaut: `http://localhost:11434`)
- `MODEL_NAME`: Modèle LLM (défaut: `llama3.1:8b`)
- `EMBEDDING_MODEL`: Modèle d'embeddings (défaut: `sentence-transformers/all-MiniLM-L6-v2`)

## Construction de la base de connaissances

### 1. Scraper le site ONSSA
```bash
python scripts/scrape_onssa.py
```
Télécharge ~60 pages du site ONSSA dans `data/raw/`.

### 2. Nettoyer et découper
```bash
python scripts/clean_text.py
```
Nettoie le texte et crée des chunks dans `data/chunks/`.

### 3. Construire l'index
```bash
python scripts/build_index.py
```
Crée les embeddings et l'index FAISS dans `index/`.

### 4. Valider
```bash
python scripts/validate_index.py
```
Vérifie que l'index est cohérent et fonctionnel.

## Lancement de l'application

```bash
streamlit run app/main.py
```

L'application s'ouvre dans le navigateur sur `http://localhost:8501`.

## Résolution de problèmes

### Ollama ne répond pas
- Vérifier qu'Ollama est démarré: `ollama list`
- Vérifier l'URL dans `.env`

### Index non trouvé
- Relancer les scripts de construction dans l'ordre

### Erreur d'embedding
- Vérifier la connexion internet (premier téléchargement du modèle)
- Vérifier l'espace disque disponible
