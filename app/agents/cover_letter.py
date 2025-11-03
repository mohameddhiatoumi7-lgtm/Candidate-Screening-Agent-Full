from .base_agent import BaseAgent
from .langchain_compat import PromptTemplate
import json

class CoverLetterAgent(BaseAgent):
    def generate_letter(self, cv_json: dict, job_json: dict) -> str:
        """
        Generate a professional cover letter based on a candidate CV and a job description,
        following the provided structured template.
        """
        prompt_template = self.prompts['cover_letter']

        # Create the prompt
        prompt = PromptTemplate(input_variables=["cv_json", "job_json"], template=prompt_template)
        formatted_prompt = prompt.format(cv_json=json.dumps(cv_json), job_json=json.dumps(job_json))

        # Call the LLM via BaseAgent
        response = self.ask(formatted_prompt)
        return response