# Recrutement Intelligent 🚀

Ce projet est une API de recrutement intelligent conçue pour automatiser et améliorer le processus d'embauche. Elle utilise des modèles de langage (LLM) via `crewai` et Google Gemini pour analyser des CVs, les comparer à des offres d'emploi, générer des questions d'entretien, et bien plus encore.

## Architecture du Projet

Le projet suit une architecture modulaire pour séparer les préoccupations et faciliter la maintenance.

```
project_pi/
├── app/
│   ├── agents/         # Logique métier des agents IA (parsing, matching, etc.)
│   ├── core/           # Configuration centrale (ex: chargement de l'API Key)
│   ├── orchestrator/   # Tâches CrewAI qui utilisent les agents
│   ├── routes/         # Endpoints de l'API FastAPI
│   ├── schemas/        # Modèles Pydantic pour la validation des données
│   └── main.py         # Point d'entrée de l'application FastAPI
├── .venv/              # Environnement virtuel Python
├── .env                # Fichier pour les variables d'environnement (non versionné)
└── requirements.txt    # Dépendances du projet
```

-   **`app/main.py`**: Initialise l'application FastAPI, configure le middleware (CORS) et inclut les différents routeurs.
-   **`app/routes/`**: Chaque fichier définit un groupe d'endpoints pour une fonctionnalité spécifique (ex: `cv_routes.py` pour tout ce qui concerne les CVs).
-   **`app/schemas/`**: Contient les modèles Pydantic qui définissent la structure des données attendues en entrée et en sortie de l'API.
-   **`app/agents/`**: Le cœur intelligent de l'application. Chaque agent est une classe spécialisée dans une tâche précise (ex: `CVParserAgent` pour extraire les informations d'un CV). Ils utilisent l'API Google Gemini pour effectuer leurs tâches.
-   **`app/orchestrator/`**: Définit les `Task` de la bibliothèque `crewai`. Ces tâches combinent les agents pour réaliser des workflows complexes.

## Technologies Utilisées

-   **Backend**: FastAPI
-   **Serveur ASGI**: Uvicorn
-   **IA & LLM**:
    -   `crewai` pour l'orchestration d'agents
    -   `langchain` pour les abstractions LLM
    -   `google-genai` pour l'API Google Gemini
-   **Base de Données**:
    -   `SQLAlchemy` comme ORM
    -   `psycopg2-binary` pour la connexion à PostgreSQL
    -   `pgvector` pour le stockage et la recherche de similarité des embeddings
-   **Manipulation de Données**: `pydantic`, `numpy`, `pandas`
-   **Gestion de Fichiers**: `pdfminer.six` (lecture de PDF), `fpdf2` (création de PDF)
-   **Configuration**: `python-dotenv`

## 🚀 Installation et Lancement

Suivez ces étapes pour mettre en place et lancer le projet localement.

### 1. Prérequis

-   Python 3.11 ou supérieur
-   Une base de données PostgreSQL avec l'extension `pgvector` activée.

### 2. Configuration de l'Environnement

**a. Clonez le projet** (si ce n'est pas déjà fait)

**b. Créez un fichier `.env`**

À la racine du projet, créez un fichier nommé `.env` et ajoutez-y votre clé d'API Google Gemini. Vous pouvez vous baser sur le modèle `.env.example` s'il existe.

```env
# c:\Users\DELL\Desktop\project_pi\.env

GOOGLE_GENAI_API_KEY="VOTRE_CLE_API_ICI"
DATABASE_URL="postgresql://user:password@host:port/database"
```

**c. Créez et activez un environnement virtuel**

Ouvrez un terminal à la racine du projet (`c:\Users\DELL\Desktop\project_pi`).

```bash
# Créer l'environnement
py -3.11 -m venv .venv

# Activer l'environnement (Windows)
.\.venv\Scripts\activate
```

### 3. Installation des Dépendances

Avec l'environnement virtuel activé, installez toutes les bibliothèques nécessaires.

```bash
pip install -r requirements.txt
```

### 4. Lancement de l'Application

Vous pouvez maintenant démarrer le serveur de développement.

```bash
uvicorn app.main:app --reload
```

-   `app.main`: Indique à uvicorn de trouver le fichier `main.py` dans le dossier `app/`.
-   `:app`: Spécifie que l'objet FastAPI à exécuter s'appelle `app`.
-   `--reload`: Le serveur redémarrera automatiquement à chaque modification du code.

L'API sera accessible à l'adresse **`http://127.0.0.1:8000`**.

Vous pouvez consulter la documentation interactive de l'API (Swagger UI) en vous rendant sur **`http://127.0.0.1:8000/docs`**.

## Aperçu des Endpoints Principaux

-   `POST /agents/cv/parse-and-embed`: Uploadez un CV en PDF pour l'analyser et le préparer pour l'embedding.
-   `POST /agents/job/embed`: Uploadez une description de poste pour la préparer pour l'embedding.
-   `POST /agents/matcher/match`: Compare un CV et une offre d'emploi pour calculer un score de compatibilité.
-   `POST /agents/cover_letter/generate_pdf`: Génère une lettre de motivation en PDF.

---
*Ce README a été généré pour vous aider à démarrer. N'hésitez pas à le compléter avec plus de détails sur la configuration de la base de données ou des exemples d'utilisation.*
