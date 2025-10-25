from .base_agent import BaseAgent
from .langchain_compat import PromptTemplate
import json

class InterviewAgent(BaseAgent):
    def generate_questions(self, cv_json, job_json) -> dict:
        prompt_template = """
Based on the candidate CV (JSON) and job description (JSON), generate 10 interview questions evaluating:
- technical skills
- problem-solving
- experience
- soft skills
- cultural fit
Return JSON:
{{"questions": [{{"id":1,"question":"..."}}, ..., {{"id":10,"question":"..."}}]}}
Candidate: {cv_json}
Job: {job_json}
"""
        prompt = PromptTemplate(
            input_variables=["cv_json", "job_json"],
            template=prompt_template
        )

        formatted = prompt.format(cv_json=cv_json, job_json=job_json)
        response = self.ask(formatted)

        try:
            return json.loads(response)
        except Exception:
            return {"raw_response": response}