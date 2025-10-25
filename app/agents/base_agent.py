try:
    from google import genai
    from google.genai import types
except Exception as e:
    raise ImportError(
        "The package 'google-genai' is required but could not be imported. "
        "Install it in your virtual environment (pip install google-genai) "
        "or ensure no local module named 'google' is shadowing the package. "
        f"Original error: {e}"
    )
# Use compatibility shim for langchain imports
from .langchain_compat import PromptTemplate

class BaseAgent:
    def __init__(self, api_key: str, model: str = "gemini-2.5-pro"):
        if not api_key:
            raise ValueError("L'api_key ne peut pas être vide.")
        # genai.configure(api_key=api_key)  # Ligne supprimée car non supportée
        self.client = genai.Client(api_key=api_key)
        self.model = model

    def ask(self, prompt: str) -> str:
        contents = [types.Content(role="user", parts=[types.Part.from_text(text=prompt)])]
        config = types.GenerateContentConfig()
        response = self.client.models.generate_content(model=self.model, contents=contents, config=config)
        return response.text or ""