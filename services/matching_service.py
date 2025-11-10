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

    # Retrieve the candidate CV
    cv_result = cv_vs._collection.get(ids=[cv_id], include=["documents", "metadatas"])
    if not cv_result["ids"]:
        raise ValueError(f"CV {cv_id} not found.")
   
    cv_corpus = cv_result["documents"][0]
    cv_metadata = cv_result["metadatas"][0]

    # Retrieve top 15 most similar jobs
    results = job_vs.similarity_search_with_score(cv_corpus, k=15)

    matches = []
    for doc, distance in results:
        job_id = doc.metadata["id"]
        description = doc.metadata["description"]
        title = doc.metadata["title"]
        job_corpus = doc.page_content
        similarity_score = max(0, 1 - distance)

        # --- Engineered prompt: Score FIRST, then explanation ---
        prompt = PromptTemplate.from_template(
            """You are an expert technical recruiter.
                Compare the candidate CV with the job description and evaluate the match.

                Candidate CV:
                {cv_corpus}

                Job Description:
                {job_corpus}

                Please respond **strictly** in the following format:

                Score: [a number between 0 and 100]
                Explanation: [a detailed explanation of why you gave this score, covering skills match, experience, and job requirements.]
            """
        )

        formatted_prompt = prompt.format_prompt(
            cv_corpus=cv_corpus,
            job_corpus=job_corpus
        ).to_string()

        response = llm.invoke(formatted_prompt)
        raw_output = response.content.strip()

        # --- Try to parse the LLM response cleanly ---
        try:
            score_part = raw_output.split("Explanation:")[0]
            llm_score = int(score_part.replace("Score:", "").strip())
            explanation = raw_output.split("Explanation:")[1].strip()
        except Exception:
            llm_score = 0
            explanation = raw_output

        rnd = round(similarity_score, 4)

        matches.append({
            "cv_id": cv_id,
            "job_id": job_id,
            "description": description,
            "title": title,
            "similarity_score": rnd,
            "llm_score": llm_score,
            "llm_explanation": explanation,
            "llm_raw_output": raw_output ,
            "final_score": (llm_score/100)*0.6 + rnd*0.4
        })

    # Sort by LLM score descending
    return sorted(matches, key=lambda x: x["llm_score"], reverse=True)

def match_jobs_to_cvs(job_id: str) -> List[Dict]:
    cv_vs = get_vectorstore("cvs")
    job_vs = get_vectorstore("jobs")

    # Retrieve the job description
    job_result = job_vs._collection.get(ids=[job_id], include=["documents", "metadatas"])
    if not job_result["ids"]:
        raise ValueError(f"Job {job_id} not found.")
    
    job_corpus = job_result["documents"][0]
    description = job_result["metadatas"][0]["description"]
    title = job_result["metadatas"][0]["title"]


    # Retrieve top 15 most similar CVs
    results = cv_vs.similarity_search_with_score(job_corpus, k=15)

    matches = []
    for doc, distance in results:
        cv_id = doc.metadata["id"]
        cv_corpus = doc.page_content
        similarity_score = max(0, 1 - distance)

        # --- Engineered prompt: Score FIRST, then explanation ---
        prompt = PromptTemplate.from_template(
            """You are an expert technical recruiter.
                Compare the job description with the candidate CV and evaluate how well the candidate fits the job.

                Job Description:
                {job_corpus}

                Candidate CV:
                {cv_corpus}

                Please respond **strictly** in the following format:

                Score: [a number between 0 and 100]
                Explanation: [a detailed explanation of why you gave this score, covering skills match, experience, and job requirements.]
            """
        )

        formatted_prompt = prompt.format_prompt(
            job_corpus=job_corpus,
            cv_corpus=cv_corpus
        ).to_string()

        response = llm.invoke(formatted_prompt)
        raw_output = response.content.strip()

        # --- Parse the LLM response ---
        try:
            score_part = raw_output.split("Explanation:")[0]
            llm_score = int(score_part.replace("Score:", "").strip())
            explanation = raw_output.split("Explanation:")[1].strip()
        except Exception:
            llm_score = 0
            explanation = raw_output
        
        rnd = round(similarity_score, 4)

        matches.append({
            "job_id": job_id,
            "cv_id": cv_id,
            "title": title,
            "description": description,
            "similarity_score": rnd,
            "llm_score": llm_score,
            "llm_explanation": explanation,
            "llm_raw_output": raw_output,
            "final_score": (llm_score/100)*0.6 + rnd*0.4
        })

    # Sort by final score descending (or LLM score if you prefer)
    return sorted(matches, key=lambda x: x["llm_score"], reverse=True)
