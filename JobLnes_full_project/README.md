
# Plateforme de recrutement intelligent et de matching  candidats-recruteurs (Multi-Agents)

NueraHire est une plateforme intelligente conçue pour rationaliser le processus de recrutement pour les recruteurs et améliorer l'expérience de recherche d'emploi pour les candidats. La plateforme s'appuie sur une architecture à base d'agents pour automatiser des tâches telles que l'analyse de CV, la mise en correspondance de postes et la génération de contenu.

## Scénarios d'utilisation

### Pour les candidats

**1. Inscription et création de profil transparentes**

*   **Inscription :** Les candidats peuvent créer un compte sur la plateforme NueraHire.
*   **Téléchargement de CV :** Après l'inscription, les candidats peuvent télécharger leur CV au format PDF.
*   **Remplissage automatique du profil :** Le système analyse automatiquement le CV téléchargé et remplit les informations du profil du candidat, y compris les informations personnelles, l'expérience professionnelle, la formation, les compétences, etc.
*   **Gestion du profil :** Les candidats peuvent consulter, modifier et mettre à jour les informations de leur profil à tout moment.

**2. Recherche d'emploi et candidature intelligentes**

*   **Recherche d'emploi :** Les candidats peuvent rechercher des offres d'emploi en fonction de mots-clés, de lieu et d'autres filtres.
*   **Recommandations de postes :** Le système recommande de manière proactive des offres d'emploi pertinentes aux candidats en fonction de leur profil et de leur CV.
*   **Génération de lettres de motivation :** Lorsqu'un candidat trouve un emploi qui l'intéresse, le système peut générer une lettre de motivation personnalisée et adaptée à la description du poste.

**3. Outils d'amélioration de carrière**

*   **Booster de carrière :** Les candidats peuvent recevoir des conseils personnalisés sur la manière d'améliorer leur parcours professionnel, y compris des suggestions de compétences à acquérir et de domaines sur lesquels se concentrer.
*   **Parcours d'apprentissage :** Le système peut générer un parcours d'apprentissage personnalisé pour aider les candidats à acquérir de nouvelles compétences et à atteindre leurs objectifs de carrière.
*   **Préparation aux entretiens :** Les candidats peuvent s'entraîner aux entretiens avec un agent d'entretien IA qui peut poser des questions pertinentes et fournir des commentaires.

### Pour les recruteurs

**1. Publication et analyse d'offres d'emploi sans effort**

*   **Publication d'offres d'emploi :** Les recruteurs peuvent créer et publier des offres d'emploi sur la plateforme.
*   **Analyse des descriptions de poste :** Le système analyse les descriptions de poste pour extraire les exigences, les compétences et les qualifications clés.

**2. Mise en correspondance et présélection automatisées des candidats**

*   **Mise en correspondance intelligente :** Le système met automatiquement en correspondance les candidats de la base de données avec les offres d'emploi publiées en fonction de la pertinence de leur profil et de leur CV.
*   **Présélection des candidats :** Les recruteurs peuvent consulter une liste restreinte de candidats qualifiés pour chaque offre d'emploi, ce qui leur permet d'économiser du temps et des efforts dans le processus de sélection.
*   **Consultation des profils :** Les recruteurs peuvent consulter les profils détaillés des candidats présélectionnés, y compris leur CV analysé et leurs informations de profil.

## Architecture

La plateforme NueraHire repose sur une architecture à base d'agents :

*   **Backend :** Python / FastAPI (`app/`). Il porte la logique métier, l'orchestration des agents (CrewAI) et les API REST (CV, offres, matching, lettres de motivation, entretiens, parcours de carrière, tableau de bord recruteur, etc.).
*   **Frontend :** Next.js / React / TypeScript (`joblens_frontend/`), avec une interface pour les candidats et pour les recruteurs.
*   **Agents :** chaque agent a une tâche précise (analyse de CV, analyse d'offre, matching, lettre de motivation, classement, recommandation d'offres, etc.). Ils utilisent des LLM (Google GenAI) et des embeddings (sentence-transformers).
*   **Base de données :** MongoDB (connexion locale par défaut : `mongodb://localhost:27017`).

La description fonctionnelle détaillée du frontend se trouve dans `architecture.md`.

## Structure du dossier

```
JobLnes_full_project/
├── app/                # Backend FastAPI (agents, routes, orchestrateur, schémas)
├── joblens_frontend/   # Frontend Next.js
├── scripts/            # Scripts utilitaires
├── architecture.md     # Description fonctionnelle du frontend
└── requirements.txt    # Dépendances Python
```

## Pour commencer

### Prérequis

*   Python 3.9+
*   Node.js 18+
*   MongoDB en cours d'exécution sur `localhost:27017`
*   Une clé d'API Google GenAI

### Installation

1.  **Clonez le dépôt et placez-vous dans le dossier du projet :**
    ```bash
    git clone https://github.com/mohameddhiatoumi7-lgtm/Candidate-Screening-Agent-Full.git
    cd Candidate-Screening-Agent-Full/JobLnes_full_project
    ```

2.  **Installez les dépendances du backend :**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configurez la clé d'API :**
    ```bash
    export GOOGLE_GENAI_API_KEY="votre_cle"
    ```

4.  **Installez les dépendances du frontend :**
    ```bash
    cd joblens_frontend
    npm install
    ```

### Exécution de l'application

1.  **Démarrez le serveur backend** (depuis `JobLnes_full_project`) :
    ```bash
    uvicorn app.main:app --reload
    ```
    La documentation interactive de l'API est disponible sur `http://localhost:8000/docs`.

2.  **Démarrez le frontend** (depuis `JobLnes_full_project/joblens_frontend`) :
    ```bash
    npm run dev
    ```
    L'application est alors disponible sur `http://localhost:3000`.
