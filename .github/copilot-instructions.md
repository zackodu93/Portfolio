# Instructions pour les Agents IA - Portfolio Interactif

## Architecture Globale

Ce projet implémente une **application conversationnelle RAG (Retrieval-Augmented Generation)** déployée sur **Streamlit**.

**Pipeline de données :**
```
data/*.md (fichiers profil) 
  → ingest_data.py (chunking par sections ##)
  → Upstash Vector (base de données vectorielle)
  → agent.py (Agent Groq + outil search_portfolio)
  → app.py (Interface Streamlit)
```

**Composants clés :**
- **Upstash Vector** : Index vectoriel hybride (dense BAAI/bge-m3 + sparse BM25) pour recherche sémantique
- **Groq API** : LLM ultra-rapide (modèle: `openai/gpt-oss-120b`)
- **openai-agents** : Bibliothèque pour orchestrer l'agent avec function tools
- **Streamlit** : Interface web interactive avec gestion d'état et historique

## Patterns Spécifiques du Projet

### 1. Chunking des Documents (ingest_data.py)
Les fichiers Markdown sont divisés **par sections de niveau 2 (`##`)**, pas par taille fixe.
```python
# Exemple: "# Intro\n## Section1\nContenu1\n## Section2\nContenu2"
# → 3 chunks: intro, "## Section1\n...", "## Section2\n..."
chunks = f.read().split("\n## ")
```
**Raison** : Préserver la structure logique du profil et améliorer la récupération contextuelle.

### 2. Fonction Tool avec Métadonnées
L'agent utilise `@function_tool` pour accéder aux données via `search_portfolio()`.
```python
# agent.py - Décorateur function_tool transforme en outil utilisable par l'agent
@function_tool
def search_portfolio(query: str) -> str:
    # Retourne : source metadata + contenu texte des top-k résultats
```
**Important** : L'outil enrichit chaque résultat avec `metadata['source']` (nom du fichier) pour traçabilité.

### 3. Conventions Linguistiques
- **Français obligatoire** : Variables, docstrings, commentaires, instructions de l'agent
- **Tone de l'agent** : "Professionnel, direct, analytique, concis"
- **Règle importante** : L'agent ne dit jamais "D'après les extraits..." ou "Je ne trouve pas...". Il synthétise silencieusement.

### 4. Gestion d'État Streamlit (app.py)
```python
st.session_state.messages  # Historique persistant pendant la session
# Format: {"role": "user"|"assistant", "content": str}
```
- Messages utilisateur déclenchent `st.rerun()` pour rafraîchir
- Streaming simulé mot-par-mot (délai 20ms) **sur le texte uniquement**
- Bouton CV HTML injecté conditionnellement si query contient CV/curriculum/résumé/télécharger

## Workflows Critiques

### Lancer l'App Localement
```bash
# 1. Variables d'environnement (.env)
GROQ_API_KEY=<ta_clé>
UPSTASH_VECTOR_REST_URL=<url>
UPSTASH_VECTOR_REST_TOKEN=<token>

# 2. Installation & lancement
pip install -r requirements.txt
streamlit run src/app.py
```

### Réindexer les Données
```bash
# Supprime l'ancien index Upstash et charge data/*.md
python src/ingest_data.py
```
**Note** : Modifie toujours les fichiers dans `data/` avec structure `# Titre\n## Section\nContenu`.

## Points d'Intégration

| Composant | Rôle | Entrée | Sortie |
|-----------|------|--------|--------|
| `ingest_data.py` | Ingestion batch | Fichiers MD | Upstash Vector |
| `agent.py` | Orchi agent + outil RAG | Query utilisateur | Réponse structurée |
| `app.py` | Interface + streaming | Query utilisateur | Affichage progressif + CV optionnel |
| Upstash Vector | Récupération sémantique | Requête vectorisée | Top-6 chunks + métadonnées |

## Conventions de Code

- **Type hints obligatoires** : `def func(x: str) -> str:`
- **Docstrings détaillées** : Explique le quoi, le pourquoi et les exemples
- **Gestion d'erreurs** : Try/except avec messages utilisateur clairs, pas de stacktraces brutes
- **Variables d'environnement** : Charger via `dotenv.load_dotenv()`, accéder via `os.getenv()`

## Dépendances Clés

- `streamlit==1.52.2` : Framework web
- `upstash-vector==0.8.0` : Client Python pour index vectoriel
- `openai-agents==0.6.5` : Orchi agent avec function tools
- `python-dotenv` : Gestion variables d'environnement
- `groq` API (via openai-agents)

## Pièges Courants

1. **Index Upstash vide** : Oublier de lancer `ingest_data.py` après modifications des fichiers `data/`
2. **Métadonnées manquantes** : Vérifier que `metadata={'source': filename}` est défini lors du upsert
3. **Réponses incohérentes** : L'agent synthétise silencieusement ; ajouter des logs de debug dans `search_portfolio()`
4. **Streaming UI** : Le placeholder `.markdown()` doit être appelé dans la boucle `stream_text()`, pas après
