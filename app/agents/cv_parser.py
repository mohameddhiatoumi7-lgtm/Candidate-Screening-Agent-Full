from .base_agent import BaseAgent
import json

class CVParserAgent(BaseAgent):
    def parse_cv(self, cv_text: str) -> dict:
        """
        Analyse le CV et renvoie un JSON structuré avec :
        personal_info, summary, education, experience, skills, certifications, languages, projects
        """

        # Prompt sécurisé avec toutes les accolades échappées
        prompt = f"""
You are a professional HR assistant. Analyze the following CV and extract all relevant information in a structured JSON format.
Use the following schema strictly:

{{
  "personal_info": {{ "name": "", "email": "", "phone": "", "address": "", "linkedin": "", "github": "" }},
  "summary": "",
  "education": [{{"degree": "", "school": "", "start_year": "", "end_year": "", "details": ""}}],
  "experience": [{{"title": "", "company": "", "start_date": "", "end_date": "", "location": "", "responsibilities": ""}}],
  "skills": [],
  "certifications": [{{"name": "", "date": ""}}],
  "languages": [{{"language": "", "level": ""}}],
  "projects": [{{"name": "", "description": "", "technologies": ""}}]
}}

Return ONLY valid JSON. Do not add any text outside the JSON.

CV text: {cv_text}
"""

        # Appel au LLM via self.ask
        response = self.ask(prompt)

        # Tenter de parser le JSON
        try:
            parsed = json.loads(response)
            return parsed
        except json.JSONDecodeError:
            # Si le JSON est invalide, tenter de nettoyer le texte
            return self._attempt_fix_json(response)

    def _attempt_fix_json(self, text: str) -> dict:
        """
        Tentative simple pour corriger un JSON mal formé
        """
        try:
            start = text.find("{")
            end = text.rfind("}") + 1
            json_text = text[start:end]
            return json.loads(json_text)
        except Exception:
            # Fallback final si échec
            return {"raw_response": text}
