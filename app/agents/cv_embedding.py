"""
=========================================================
AGENT DE TRAITEMENT NLP & EMBEDDING POUR CV JSON
=========================================================

Ce module contient l agent spcialis dans le traitement
smantique des CV au format JSON. Son rle est d extraire,
de nettoyer et de structurer les informations textuelles
pour les prparer l embedding.
"""

import json
import re
from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.core.config import GOOGLE_GENAI_API_KEY
from bson import ObjectId

def clean_mongo_ids(data):
    if isinstance(data, dict):
        return {k: clean_mongo_ids(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [clean_mongo_ids(i) for i in data]
    elif isinstance(data, ObjectId):
        return str(data)
    else:
        return data

class CvEmbeddingAgent(BaseAgent):
    """
    Agent charg de transformer un CV JSON en un corpus de texte
    nettoy et structur, prt pour l embedding.
    """
    def __init__(self, model="gemini-2.5-pro"):
        """
        Initialise l agent avec la cl API et le modle spcifi.
        """
        if not GOOGLE_GENAI_API_KEY:
            raise ValueError("La cl API GOOGLE_GENAI_API_KEY est manquante.")
        super().__init__(api_key=GOOGLE_GENAI_API_KEY, model=model)

    def process_cv_json(self, cv_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Orchestre le traitement d un CV JSON.

        Args:
            cv_data (Dict[str, Any]): Le contenu du CV pars au format JSON.

        Returns:
            Dict[str, Any]: Un dictionnaire contenant les donnes extraites
                            et le corpus prt pour l embedding.
        """
        prompt = self._build_prompt(cv_data)
        raw_response = ""
        try:
            raw_response = self.ask(prompt)
            # Essayer de trouver un bloc de code JSON dmarqu
            json_match = re.search(r'```json\s*(\{.*\})\s*```', raw_response, re.DOTALL)
            if not json_match:
                # Sinon, chercher le premier objet JSON global
                json_match = re.search(r'\{.*\}', raw_response, re.DOTALL)

            if not json_match:
                raise json.JSONDecodeError("Aucun objet JSON trouv dans la rponse du LLM.", raw_response, 0)
            
            # Extraire le contenu JSON (groupe 1 si dmarqu, sinon le match complet)
            json_content = json_match.group(1) if len(json_match.groups()) > 0 else json_match.group(0)
            return json.loads(json_content)

        except json.JSONDecodeError as e:
            print(f"Erreur de dcodage JSON: {e}\nRponse brute reue:\n{raw_response}")
            return {
                "error": "JSON_DECODE_ERROR",
                "message": "Failed to parse LLM response as JSON.",
                "raw_response": raw_response
            }
        except Exception as e:
            print(f"Erreur inattendue pendant le traitement du CV: {e}")
            return {
                "error": "PROCESSING_ERROR",
                "message": str(e),
                "raw_response": raw_response
            }

    def _build_prompt(self, data: Dict[str, Any]) -> str:
        """
        Construit le prompt pour le LLM partir des donnes du CV.
        """
        data_sample = clean_mongo_ids(data.copy())
        # Tronquer les champs potentiellement longs pour l exemple dans le prompt
        if 'experience' in data_sample:
            exp_str = json.dumps(data_sample['experience'])
            if len(exp_str) > 500:
                data_sample['experience'] = exp_str[:500] + "..."

        return f'''
You are an expert NLP and embedding engineer. You will receive a parsed CV JSON and must extract and preprocess all text data to make it embedding-ready.

### TASK
Analyze the input JSON and:
1.  **Extract semantically relevant information** for job matching:
    - Skills (technical and soft)
    - Technologies (tools, frameworks, programming languages)
    - Work experience (roles, missions, achievements)
    - Projects (academic or professional, with tech used)
    - Certifications or trainings
    - Domains or industries

2.  **Preprocess text**:
    - Translate to English if needed.
    - Convert to lowercase.
    - Remove punctuation, digits, and special characters.
    - Remove common stopwords.
    - Apply lemmatization to normalize words.

3.  **Build a unified clean corpus string** (for embeddings) that combines all key information into a single, coherent text.

### OUTPUT
Return ONLY a valid JSON object with the following structure. Do not include any markdown formatting or other text outside the JSON.
{{
  "original_json": {json.dumps(data_sample, ensure_ascii=False)},
  "structured_extraction": {{
    "skills": ["python", "data analysis", "communication"],
    "technologies": ["pandas", "scikit-learn", "tensorflow"],
    "experience": ["developed machine learning models for fraud detection", "led a team of 5 data analysts"],
    "projects": ["created a stock prediction model using lstm networks"],
    "certifications": ["google certified professional data engineer"],
    "domains": ["fintech", "e-commerce"]
  }},
  "embedding_ready_corpus": "<one single cleaned, normalized, and comprehensive text string for embedding>"
}}

### INPUT JSON
{json.dumps(clean_mongo_ids(data), ensure_ascii=False, indent=2)}
'''

# =========================================================
# 🧩 Exemple d utilisation (pour test unitaire)
# =========================================================
if __name__ == '__main__':
    # Ceci est un exemple pour tester le module directement.
    # Dans l application, l agent sera appel par l orchestrateur.
    
    print("🚀 Dmarrage du test de CvEmbeddingAgent...")

    # Donne d exemple (simule un JSON de CV pars)
    sample_cv = {
        "nom": "Jeanne Dupont",
        "contact": {
            "email": "jeanne.d@email.com",
            "linkedin": "/in/jeannedupont"
        },
        "experience": [
            {
                "poste": "Dveloppeuse Full-Stack",
                "entreprise": "Tech Solutions Inc.",
                "dure": "2020-Prsent",
                "missions": [
                    "Dveloppement de nouvelles fonctionnalits pour une app web en React et Node.js.",
                    "Maintenance de la base de donnes PostgreSQL.",
                    "Collaboration avec les quipes produit pour dfinir les specs."
                ]
            }
        ],
        "comptences": ["Python", "JavaScript", "React", "Node.js", "SQL", "Docker", "CI/CD"],
        "projets_personnels": [
            "Cration d un bot Discord pour la modration (Python, Discord.py)"
        ],
        "langues": ["Franais (natif)", "Anglais (courant)"]
    }

    # Initialisation de l agent
    embedding_agent = CvEmbeddingAgent()

    # Traitement du CV
    print("\n📄 Traitement du CV de Jeanne Dupont...")
    result = embedding_agent.process_cv_json(sample_cv)

    # Affichage du rsultat
    if "error" in result:
        print(f"\n❌ Erreur lors du traitement :")
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print("\n✅ Traitement russi ! Rsultat :")
        print(json.dumps(result, indent=2, ensure_ascii=False))

    print("\n🎉 Test de CvEmbeddingAgent termin.")