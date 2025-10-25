"""
=========================================================
AGENT DE TRAITEMENT NLP & EMBEDDING POUR OFFRES D'EMPLOI JSON
=========================================================

Ce module contient l'agent spécialisé dans le traitement
sémantique des offres d'emploi au format JSON.
"""

import json
import re
from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.core.config import GOOGLE_GENAI_API_KEY

class JobEmbeddingAgent(BaseAgent):
    """
    Agent chargé de transformer une offre d'emploi JSON en un corpus de texte
    nettoyé et structuré, prêt pour l'embedding.
    """
    def __init__(self, model="gemini-2.5-pro"):
        if not GOOGLE_GENAI_API_KEY:
            raise ValueError("La clé API GOOGLE_GENAI_API_KEY est manquante.")
        super().__init__(api_key=GOOGLE_GENAI_API_KEY, model=model)

    def process_job_json(self, job_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Orchestre le traitement d'une offre d'emploi JSON.
        """
        prompt = self._build_prompt(job_data)
        raw_response = ""
        try:
            raw_response = self.ask(prompt)
            # Essayer de trouver un bloc de code JSON démarqué
            json_match = re.search(r'```json\s*(\{.*?\})\s*```', raw_response, re.DOTALL)
            if not json_match:
                # Sinon, chercher le premier objet JSON global
                json_match = re.search(r'\{.*?\}', raw_response, re.DOTALL)

            if not json_match:
                raise json.JSONDecodeError("Aucun objet JSON trouvé dans la réponse du LLM.", raw_response, 0)
            
            # Extraire le contenu JSON (groupe 1 si démarqué, sinon le match complet)
            json_content = json_match.group(1) if len(json_match.groups()) > 0 else json_match.group(0)
            return json.loads(json_content)

        except json.JSONDecodeError as e:
            print(f"Erreur de décodage JSON: {e}\nRéponse brute reçue:\n{raw_response}")
            return {
                "error": "JSON_DECODE_ERROR",
                "message": "Failed to parse LLM response as JSON.",
                "raw_response": raw_response
            }
        except Exception as e:
            print(f"Erreur inattendue pendant le traitement de l'offre: {e}")
            return {
                "error": "PROCESSING_ERROR",
                "message": str(e),
                "raw_response": raw_response
            }

    def _build_prompt(self, data: Dict[str, Any]) -> str:
        """
        Construit le prompt pour le LLM à partir des données de l'offre.
        """
        # Créer un échantillon des données pour ne pas surcharger le prompt
        data_sample = data.copy()
        if 'description' in data_sample and len(data_sample.get('description', '')) > 500:
            data_sample['description'] = data_sample['description'][:500] + "..."

        return f'''
You are an expert NLP and embedding engineer. You will receive a parsed job description JSON and must extract and preprocess all text data to make it embedding-ready.

### TASK
Analyze the input JSON and:
1.  **Extract semantically relevant information** for job matching:
    - Required skills (technical and soft)
    - Technologies (tools, frameworks, programming languages mentioned)
    - Key responsibilities and missions
    - Required experience level (e.g., 'Mid-Senior level')
    - Job domain or industry (e.g., 'Software Development')
    - Employment type (e.g., 'Contract', 'Full-time')

2.  **Preprocess text**:
    - Translate to English if needed.
    - Convert to lowercase.
    - Remove punctuation and special characters.
    - Remove common stopwords.
    - Apply lemmatization to normalize words.

3.  **Build a unified clean corpus string** (for embeddings) that combines all key information into a single, coherent text representing the job offer.

### OUTPUT
Return ONLY a valid JSON object with the following structure. Do not include any markdown formatting or other text outside the JSON.
{{
  "original_json": {json.dumps(data_sample, ensure_ascii=False)},
  "structured_extraction": {{
    "skills": ["skill1", "skill2", "etc."],
    "technologies": ["tech1", "tech2", "etc."],
    "responsibilities": ["mission 1", "mission 2", "etc."],
    "experience_level": "<required experience level>",
    "domain": "<job industry or field>",
    "employment_type": "<employment type>"
  }},
  "embedding_ready_corpus": "<one single cleaned, normalized, and comprehensive text string for embedding>"
}}

### INPUT JSON
{json.dumps(data, ensure_ascii=False, indent=2)}
'''

if __name__ == '__main__':
    # Exemple de données d'offre d'emploi (à remplacer par de vraies données)
    sample_job_data = {
        "title": "Développeur Full-Stack (Python/React)",
        "company": "Tech Solutions Inc.",
        "location": "Paris, France",
        "description": """Nous recherchons un développeur full-stack expérimenté pour rejoindre notre équipe dynamique.
        Le candidat idéal possède une solide expérience dans le développement d'applications web modernes.
        Il ou elle sera responsable de la conception, du développement et de la maintenance de nos plateformes.""",
        "responsibilities": [
            "Développer des fonctionnalités backend en Python avec FastAPI.",
            "Créer des interfaces utilisateur réactives avec React et TypeScript.",
            "Participer à la conception de l'architecture logicielle.",
            "Écrire des tests unitaires et d'intégration.",
            "Collaborer avec les chefs de produit et les designers."
        ],
        "requirements": [
            "3+ ans d'expérience en développement logiciel",
            "Maîtrise de Python et du framework FastAPI ou Django",
            "Excellente connaissance de JavaScript/TypeScript et React",
            "Expérience avec les bases de données SQL (PostgreSQL) et NoSQL (MongoDB)",
            "Connaissance des outils de conteneurisation (Docker, Kubernetes)",
            "Bonnes compétences en communication et travail d'équipe",
            "Anglais technique requis"
        ],
        "employment_type": "CDI (Full-time)",
        "salary_range": "50k€ - 70k€ par an"
    }

    # Pour exécuter ce test, assurez-vous que votre clé API Google GenAI
    # est définie dans une variable d'environnement GOOGLE_GENAI_API_KEY
    # ou dans un fichier .env à la racine du projet.
    print("="*50)
    print("DÉBUT DU TEST DE L'AGENT D'EMBEDDING D'OFFRES")
    print("="*50)
    
    print("\nInitialisation de l'agent...")
    try:
        # Note: L'initialisation de BaseAgent charge les variables d'environnement
        # depuis le fichier .env s'il existe, donc GOOGLE_GENAI_API_KEY y sera lu.
        embedding_agent = JobEmbeddingAgent()
        print("Agent initialisé avec succès.")
        
        print("\nTraitement de l'offre d'emploi exemple...")
        processed_data = embedding_agent.process_job_json(sample_job_data)

        print("\n===== RÉSULTAT DU TRAITEMENT =====")
        print(json.dumps(processed_data, indent=2, ensure_ascii=False))
        print("="*34)

        if "error" in processed_data:
            print("\nLe traitement a rencontré une ERREUR.")
        else:
            print("\nTraitement terminé avec SUCCÈS.")
            print("\nCorpus prêt pour l'embedding:")
            print("-" * 28)
            print(processed_data.get("embedding_ready_corpus", "N/A"))
            print("-" * 28)

    except ValueError as e:
        print(f"\n[ERREUR D'INITIALISATION]: {e}")
        print("Veuillez vous assurer que la clé API GOOGLE_GENAI_API_KEY est configurée.")
    except Exception as e:
        print(f"\n[ERREUR INATTENDUE]: {e}")
    
    print("\n" + "="*50)
    print("FIN DU TEST")
    print("="*50)