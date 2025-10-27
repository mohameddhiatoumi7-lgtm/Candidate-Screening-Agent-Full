from langchain_huggingface import HuggingFaceEmbeddings
from typing import List

def get_embedding_model():
    return HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

def generate_embedding(text: str) -> List[float]:
    model = get_embedding_model()
    return model.embed_query(text)