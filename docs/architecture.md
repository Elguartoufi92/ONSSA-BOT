# Architecture

## Vue d'ensemble

L'application suit une architecture RAG (Retrieval-Augmented Generation) classique:

```
Utilisateur → Streamlit UI → Requête
    ↓
Embedding (sentence-transformers)
    ↓
Recherche FAISS (top-k chunks)
    ↓
Construction du prompt (contexte + question)
    ↓
Génération (Ollama LLM)
    ↓
Réponse affichée
```

## Composants

### Pipeline de données (scripts/)
1. **scrape_onssa.py** — Télécharge les pages du site ONSSA et les sauvegarde en JSON
2. **clean_text.py** — Nettoie le texte (supprime le bruit, normalise) et découpe en chunks
3. **build_index.py** — Crée les embeddings et construit l'index FAISS
4. **validate_index.py** — Vérifie la cohérence de l'index

### Application (app/)
1. **main.py** — Interface Streamlit : chat input, historique, point d'entrée
2. **retrieve.py** — Charge l'index FAISS, encode la requête, retourne les chunks les plus pertinents
3. **generate.py** — Envoie le contexte + la question à Ollama et retourne la réponse
4. **prompts.py** — Prompt système en français avec les règles de réponse
5. **session.py** — Gestion de l'état de session Streamlit (historique, modèle sélectionné)
6. **response.py** — Orchestre la réponse : filtre hors-sujet → recherche → génération
7. **sidebar.py** — Barre latérale : sélection du modèle, nombre de docs, réinitialisation
8. **config.py** — Chargement des variables d'environnement

## Décisions architecturales

### Pourquoi FAISS et pas Chroma/Weaviate ?
FAISS est léger, ne nécessite pas de serveur séparé, et fonctionne en local sans configuration. Parfait pour un projet de cette taille.

### Pourquoi sentence-transformers pour les embeddings ?
Le modèle `all-MiniLM-L6-v2` est rapide, léger (80 Mo), et produit des embeddings de qualité pour le français. Pas besoin de GPU.

### Pourquoi pas LangChain ?
Pour garder le code simple et compréhensible. Le pipeline RAG tient en 3 fonctions : encoder → rechercher → générer. LangChain ajouterait une couche de complexité inutile ici.

### Sécurité et contenu
- Réponses basées uniquement sur le contexte récupéré
- Filtre anti-conseils médicaux/vétérinaires/juridiques
- Prompt système strict qui interdit l'invention d'informations
