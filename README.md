# Candidate Screening Agent

Plateforme intelligente de présélection de candidats (**NueraHire / JobLens**) : analyse de CV, mise en correspondance CV ↔ offres d'emploi et assistance au recrutement grâce à des agents IA.

Ce dépôt regroupe trois modules indépendants.

| Dossier | Rôle | Technologies principales |
|---|---|---|
| [`JobLnes_full_project/`](JobLnes_full_project) | Application complète : backend multi-agents et interface web (candidats et recruteurs) | FastAPI, CrewAI, MongoDB, Next.js |
| [`cv_parser_roberta_base/`](cv_parser_roberta_base) | API d'analyse de CV (PDF) : extraction du nom, des compétences, de la formation, de l'expérience, etc. | FastAPI, spaCy (NER basé sur RoBERTa) |
| [`matching_process/`](matching_process) | Pipeline de mise en correspondance CV ↔ offres (RAG + score hybride) | Chroma, embeddings, LLM (Mistral via Ollama) |

## Vue d'ensemble

1. **Analyse du CV** : le module `cv_parser_roberta_base` transforme un CV PDF en données structurées (JSON).
2. **Matching** : le module `matching_process` récupère les offres les plus proches par similarité vectorielle, puis les note avec un LLM (score final hybride).
3. **Application** : `JobLnes_full_project` orchestre les agents (matching, lettre de motivation, préparation d'entretien, parcours de carrière, tableau de bord recruteur) et fournit l'interface web.

## Démarrage rapide

Chaque module a son propre `README.md` avec ses prérequis et ses commandes. Le point d'entrée est généralement :

```bash
cd JobLnes_full_project
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Structure du dépôt

```
.
├── JobLnes_full_project/     # Backend multi-agents + frontend Next.js
├── cv_parser_roberta_base/   # API d'analyse de CV
├── matching_process/         # Pipeline de matching RAG
└── README.md
```
