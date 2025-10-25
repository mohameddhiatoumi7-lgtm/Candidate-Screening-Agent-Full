# Recrutement Intelligent 🚀

Ce projet est une API de recrutement intelligent conçue pour automatiser et améliorer le processus d'embauche. Elle utilise des modèles de langage (LLM) via `crewai` et Google Gemini pour analyser des CVs, les comparer à des offres d'emploi, générer des questions d'entretien, et bien plus encore.

## Architecture du Projet

Le projet suit une architecture modulaire pour séparer les préoccupations et faciliter la maintenance.

```
candidate-screening-agent-multi_agent_process/
├── app/
│   ├── agents/
│   ├── core/
│   ├── definitions/
│   ├── embedding/
│   ├── orchestrator/
│   ├── routes/
│   ├── schemas/
│   ├── scripts/
│   ├── __init__.py
│   └── main.py
├── data/
├── scripts/
├── .env
├── .gitignore
├── architecture.md
├── README.md
└── requirements.txt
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
    -   `motor` pour la connexion asynchrone à MongoDB
-   **Manipulation de Données**: `pydantic`, `numpy`, `pandas`
-   **Gestion de Fichiers**: `pdfminer.six` (lecture de PDF), `fpdf2` (création de PDF)
-   **Configuration**: `python-dotenv`

## 🚀 Installation et Lancement

Suivez ces étapes pour mettre en place et lancer le projet localement.

### 1. Prérequis

-   Python 3.11 ou supérieur
-   Conda (recommandé)
-   Une base de données MongoDB.

### 2. Configuration de l'Environnement (avec Conda)

**a. Clonez le projet** (si ce n'est pas déjà fait)

**b. Créez un fichier `.env`**

À la racine du projet, créez un fichier nommé `.env` et ajoutez-y votre clé d'API Google Gemini et l'URL de votre base de données.

```env
GOOGLE_GENAI_API_KEY="VOTRE_CLE_API_ICI"
DATABASE_URL="mongodb://localhost:27017/"
```

**c. Créez et activez un environnement Conda**

Ouvrez un terminal à la racine du projet.

```bash
# Créez l'environnement avec Python 3.11
conda create --name recrutement-agent python=3.11

# Activez l'environnement
conda activate recrutement-agent
```

### 3. Installation des Dépendances

Avec l'environnement Conda activé, installez toutes les bibliothèques nécessaires.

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

-   `POST /workflow/upload_cv`: Uploadez un CV en PDF pour l'analyser, créer un embedding et le stocker.
-   `POST /agents/jobs/parse`: Uploadez un fichier JSON d'offres d'emploi pour les analyser.
-   `POST /agents/matcher/match`: Compare un CV et une offre d'emploi pour calculer un score de compatibilité.
-   `POST /agents/interview/generate`: Génère des questions d'entretien basées sur un CV et une offre.
-   `POST /agents/cover_letter/generate_pdf`: Génère une lettre de motivation en PDF.
-   `POST /agents/career_path/recommend`: Suggère des parcours de carrière basés sur un CV.

---
*Ce README a été mis à jour pour refléter la structure actuelle du projet et les instructions d'installation avec Conda.*