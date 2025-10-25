from .base_agent import BaseAgent
import json

class CareerPathAgent(BaseAgent):
    def generate_career_path(self, cv_json: dict) -> dict:
        """
        Analyze a candidate's CV and generate personalized career path suggestions
        based on skills, experience, and education.
        """
        prompt = f"""
You are an AI career advisor and professional profile analyst.

Analyze the following candidate profile and propose **3 realistic and attractive career paths**:
- Short-term (2 years)
- Medium-term (5 years)
- Long-term (8 to 10 years)

For each career path, provide:
- **Target job title**
- **Job description**
- **Skills to develop**
- **Recommended training or certifications**
- **Industry or domain**
- **Potential career progression**

Candidate profile (in JSON format):
{json.dumps(cv_json, indent=2)}

Return the response strictly in the following JSON format:

{{
  "career_paths": [
    {{
      "horizon": "short-term (2 years)",
      "target_role": "...",
      "description": "...",
      "skills_to_develop": ["..."],
      "recommended_training": ["..."],
      "sector": "...",
      "career_growth": "..."
    }},
    {{
      "horizon": "medium-term (5 years)",
      "target_role": "...",
      "description": "...",
      "skills_to_develop": ["..."],
      "recommended_training": ["..."],
      "sector": "...",
      "career_growth": "..."
    }},
    {{
      "horizon": "long-term (10 years)",
      "target_role": "...",
      "description": "...",
      "skills_to_develop": ["..."],
      "recommended_training": ["..."],
      "sector": "...",
      "career_growth": "..."
    }}
  ]
}}
"""

        response = self.ask(prompt)

        # Template JSON empty structure
        career_paths_template = {
            "career_paths": [
                {
                    "horizon": "short-term (2 years)",
                    "target_role": "",
                    "description": "",
                    "skills_to_develop": [],
                    "recommended_training": [],
                    "sector": "",
                    "career_growth": ""
                },
                {
                    "horizon": "medium-term (5 years)",
                    "target_role": "",
                    "description": "",
                    "skills_to_develop": [],
                    "recommended_training": [],
                    "sector": "",
                    "career_growth": ""
                },
                {
                    "horizon": "long-term (10 years)",
                    "target_role": "",
                    "description": "",
                    "skills_to_develop": [],
                    "recommended_training": [],
                    "sector": "",
                    "career_growth": ""
                }
            ]
        }

        try:
            # Try to parse the AI JSON response
            parsed_response = json.loads(response)
            
            # Update template with AI-provided values
            for i, path in enumerate(parsed_response.get("career_paths", [])):
                career_paths_template["career_paths"][i].update({
                    "target_role": path.get("target_role", ""),
                    "description": path.get("description", ""),
                    "skills_to_develop": path.get("skills_to_develop", []),
                    "recommended_training": path.get("recommended_training", []),
                    "sector": path.get("sector", ""),
                    "career_growth": path.get("career_growth", "")
                })

            return career_paths_template

        except json.JSONDecodeError:
            # If AI returns invalid JSON, return empty template
            return {
                "error": "Invalid JSON from AI response",
                "raw_response": response,
                "career_paths": career_paths_template["career_paths"]
            }
