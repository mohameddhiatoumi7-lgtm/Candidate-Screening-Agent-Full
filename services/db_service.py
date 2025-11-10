import chromadb
from typing import List, Dict
from services.embedding_service import generate_embedding

client = chromadb.PersistentClient(path="./chroma_db")

def get_collection(name: str):
    return client.get_or_create_collection(name, metadata={"hnsw:space": "cosine"})

def _flatten_job_metadata(job: Dict) -> Dict:
    struct = job.get("structured_extraction", {})
   
    def to_str(val):
        if isinstance(val, list):
            return ", ".join(str(i) for i in val)
        elif val is None:
            return ""
        else:
            return str(val)

    return {
        "id": job["_id"]["$oid"],
        "job_offer_id": job["job_offer_id"]["$oid"],
        "experience_level": to_str(struct.get("experience_level")),
        "domain": to_str(struct.get("domain")),
        "employment_type": to_str(struct.get("employment_type")),
        "skills": to_str(struct.get("skills", [])),
        "technologies": to_str(struct.get("technologies", [])),
        "responsibilities": to_str(struct.get("responsibilities", [])),
        "title": job["title"],
        "description": job["description"],
    }

def _flatten_cv_metadata(cv: Dict) -> Dict:
    pi = cv.get("personal_info", {})
   
    def to_str(val):
        return str(val) if val is not None else ""

    return {
        "id": cv["_id"]["$oid"],
        "name": to_str(pi.get("name")),
        "email": to_str(pi.get("email")),
        "file_name": to_str(cv.get("file_name")),
        "linkedin": to_str(pi.get("linkedin")),
        "github": to_str(pi.get("github")),
    }

def validate_metadata(meta: Dict):
    for k, v in meta.items():
        if not isinstance(v, (str, int, float, bool)) and v is not None:
            raise ValueError(f"Invalid metadata: {k} = {v} ({type(v)})")

def ingest_jobs(jobs: List[Dict]):
    collection = get_collection("jobs")
    ids = []
    embeddings = []
    documents = []
    metadatas = []

    for job in jobs:
        job_id = job["_id"]["$oid"]
        corpus = job["embedding_ready_corpus"]
        embedding = generate_embedding(corpus)
        metadata = _flatten_job_metadata(job)

        ids.append(job_id)
        embeddings.append(embedding)
        documents.append(corpus)
        metadatas.append(metadata)
    
    # Inside ingest_jobs / ingest_cvs, before upsert:
    for meta in metadatas:
        validate_metadata(meta)

    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas
    )
    print(f"Ingested {len(jobs)} jobs.")

def ingest_cvs(cvs: List[Dict]):
    collection = get_collection("cvs")
    ids = []
    embeddings = []
    documents = []
    metadatas = []

    for cv in cvs:
        cv_id = cv["_id"]["$oid"]
        corpus = cv["embedding"]
        embedding = generate_embedding(corpus)
        metadata = _flatten_cv_metadata(cv)

        ids.append(cv_id)
        embeddings.append(embedding)
        documents.append(corpus)
        metadatas.append(metadata)

    # Inside ingest_jobs / ingest_cvs, before upsert:
    for meta in metadatas:
        validate_metadata(meta)

    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas
    )
    print(f"Ingested {len(cvs)} CVs.")