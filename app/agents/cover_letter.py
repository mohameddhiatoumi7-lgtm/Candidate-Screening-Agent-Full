from .base_agent import BaseAgent
from .langchain_compat import PromptTemplate
import json

class CoverLetterAgent(BaseAgent):
    def generate_letter(self, cv_json: dict, job_json: dict) -> str:
        """
        Generate a professional cover letter based on a candidate CV and a job description,
        following the provided structured template.
        """
        prompt_template = """
You are a professional HR assistant. Write a concise, professional cover letter in English following this structure:

1. Candidate's name and contact info at the top.
2. Address the letter to the hiring company (from the job description).
3. Start with "Dear Hiring Manager" or "Madam/Sir".
4. Mention your current studies or professional position.
5. Highlight relevant skills and experience matching the job.
6. Mention motivation for applying to this specific company.
7. Keep a professional, polite, and formal tone.
8. End with availability and a polite closing (e.g., "Sincerely," with candidate name).

Use the candidate CV and job description to fill in relevant details.
Return the cover letter only as plain text.

Candidate CV: {cv_json}
Job Description: {job_json}
"""

        # Create the prompt
        prompt = PromptTemplate(input_variables=["cv_json", "job_json"], template=prompt_template)
        formatted_prompt = prompt.format(cv_json=json.dumps(cv_json), job_json=json.dumps(job_json))

        # Call the LLM via BaseAgent
        response = self.ask(formatted_prompt)
        return response