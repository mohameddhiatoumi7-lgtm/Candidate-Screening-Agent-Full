from typing import List, Dict
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate
from services.embedding_service import get_embedding_model
from langchain_community.vectorstores import Chroma

llm = ChatOllama(model="mistral")

def get_vectorstore(collection_name: str):
    embedding_fn = get_embedding_model()
    return Chroma(
        collection_name=collection_name,
        persist_directory="./chroma_db",
        embedding_function=embedding_fn
    )

def match_cv_to_jobs(cv_id: str) -> List[Dict]:
    cv_vs = get_vectorstore("cvs")
    job_vs = get_vectorstore("jobs")

    # Get CV
    cv_result = cv_vs._collection.get(ids=[cv_id], include=["documents", "metadatas"])
    if not cv_result["ids"]:
        raise ValueError(f"CV {cv_id} not found.")
   
    cv_corpus = cv_result["documents"][0]
    cv_metadata = cv_result["metadatas"][0]

    # Search top 5 jobs
    results = job_vs.similarity_search_with_score(cv_corpus, k=5)

    matches = []
    for doc, distance in results:
        job_id = doc.metadata["id"]
        job_corpus = doc.page_content  # This is the document (corpus)
        similarity_score = max(0, 1 - distance)  # Convert distance to similarity

        # LLM explanation
        prompt = PromptTemplate.from_template(
            """Compare CV and Job. Provide fit explanation and score 0-100.

            CV: {cv_corpus}
            Job: {job_corpus}

            Response format:
            Explanation: [your reasoning]
            Score: [0-100]
            """
        )
        chain = prompt | llm
        response = chain.invoke({"cv_corpus": cv_corpus, "job_corpus": job_corpus}).content

        try:
            explanation = response.split("Score:")[0].replace("Explanation:", "").strip()
            llm_score = int(response.split("Score:")[1].strip())
        except:
            explanation = response
            llm_score = 0

        matches.append({
            "cv_id": cv_id,
            "job_id": job_id,
            "similarity_score": round(similarity_score, 4),
            "llm_explanation": explanation,
            "llm_score": llm_score
        })

    return sorted(matches, key=lambda x: x["llm_score"], reverse=True)