# CV-Job Matching Pipeline (RAG + Hybrid Scoring)

This project implements an **AI-powered candidate-to-job matching system** using **retrieval-augmented generation (RAG)** combined with **vector similarity** and **LLM scoring**. It efficiently ranks job offers for a candidate based on both **embedding similarity** and **LLM evaluation of skills and experience**.

---

## Features

* **Data Ingestion**:
  Ingest CVs and Job Offers from JSON files, generate embeddings, and store them in a persistent **Chroma vector database**.

* **RAG Retrieval**:
  Retrieve the **top 15 job offers** for a candidate using **vector similarity**.

* **LLM Scoring**:
  Use **Mistral via Ollama** to generate a detailed **score + explanation** for each candidate-job pair.

* **Hybrid Final Score**:
  Combine vector similarity and LLM score:

  ```
  final_score = 0.6 * (llm_score / 100) + 0.4 * similarity_score
  ```

* **JSON Output**:
  Returns a ranked list of jobs with:

  * similarity_score
  * llm_score
  * llm_explanation
  * final_score

---

## System Architecture
The pipeline consists of three main layers:

![System workflow Diagram](system_diagram.png)

1. **API Layer (FastAPI)**

   * Endpoints:

     * `POST /api/ingest` → ingest CVs and job offers
     * `GET /api/match/{cv_id}` → retrieve ranked job matches

2. **Data Ingestion Layer**

   * Embedding generation (`all-MiniLM-L6-v2`)
   * Persistent storage in **ChromaDB** (collections: `cvs` and `jobs`)

3. **Matching & Scoring Layer**

   * **Matching Service**: Retrieves candidate and top job embeddings
   * **LLM Service (Mistral)**: Generates score + explanation
   * **Scoring Engine**: Combines similarity and LLM score for final ranking

---

## Requirements

* Linux environment (Ubuntu recommended)
* Python 3.11+
* Powerful GPU (for embedding generation and LLM inference)
* Packages: see `requirements.txt`

---

## Directory Structure

```
.
├── main.py                # Entry point
├── data/
│   ├── cvs.json           # Candidate CVs
│   └── jobs.json          # Job offers
├── services/
│   ├── db_service.py      # Chroma ingestion & metadata flattening
│   ├── embedding_service.py
│   └── matching_service.py
├── models/
│   └── models.py          # Pydantic models
├── chroma_db/             # Persistent Chroma database
├── requirements.txt
└── README.md
```

---

## How to Run

1. **Install dependencies**:

```bash
pip install -r requirements.txt
```

2. **Run the main script**:

```bash
python main.py
```

> Note: Ensure that your system has a **GPU** available for embeddings and LLM inference; running on CPU may be extremely slow.

3. **API Usage**:

* **Ingest Data**:

```http
POST /api/ingest
```

* **Match Candidate CV**:

```http
GET /api/match/{cv_id}
```

Returns a JSON list of top-ranked job offers for the given candidate.

---

## Notes

* Embeddings are generated using **all-MiniLM-L6-v2**.
* ChromaDB stores **persistent embeddings** to avoid recomputation.
* Top-N vector similarity and **LLM scoring** ensure accurate and interpretable candidate-job matching.
* Hybrid scoring allows weighting between **semantic similarity** and **LLM reasoning**.
