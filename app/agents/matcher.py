from .base_agent import BaseAgent
from .langchain_compat import PromptTemplate
import json


class MatcherAgent(BaseAgent):
    def compute_match(self, cv_json, job_json) -> dict:
        prompt_template = """
Compare the candidate CV (JSON) with the job description (JSON). Return JSON with:
- "match_score": 0-100
- "strong_points": key strengths
- "weak_points": gaps
- "recommendation": Yes/No
Candidate: {cv_json}
Job: {job_json}
"""
        prompt = PromptTemplate(input_variables=["cv_json", "job_json"], template=prompt_template)
        formatted = prompt.format(cv_json=cv_json, job_json=job_json)
        response = self.ask(formatted)
        try:
            return json.loads(response)
        except Exception:
            return {"raw_response": response}
