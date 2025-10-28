# CV Parsing API (FastAPI Version)

This is a FastAPI-based backend API that allows users to upload CVs in PDF format. The application processes the uploaded file and extracts structured information such as name, email, skills, education, and experience using NLP techniques.

## Features

- Upload CVs in PDF format
- Extract structured data (name, email, phone, skills, certifications, experience, education, etc.)
- Return results in structured JSON format
- PDF validation (extension & MIME-type check)
- Swagger UI for testing and documentation
- Loads spaCy model once for performance

---

## Technologies Used

- Python 3.9+
- FastAPI
- spaCy (custom model based on RoBERTa or transformer)
- Apache Tika for PDF text extraction
- python-magic for MIME-type validation
- Swagger UI (auto-generated)

---

## Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/b-and-ai/careersbang_anj.git
cd careersbang_anj
````

### 2. Create a Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Use Roberta-base model based on spaCy Language Model 

We are using a custom model, make sure it’s placed in:

```
output/model-best/
```
![model link](https://drive.google.com/drive/folders/1J-q6UM0uhiGqqjClqmIVuB4fx_aHrirW?usp=sharing)
---

## Run the API

```bash
uvicorn main:app --reload --port 5000
```

API will be available at:

* Swagger Docs: [http://localhost:5000/docs](http://localhost:5000/docs)
* ReDoc: [http://localhost:5000/redoc](http://localhost:5000/redoc)

---

## Upload CVs

### 1. Use Swagger UI

Go to [http://localhost:5000/docs](http://localhost:5000/docs) and use the `/upload-cv/` endpoint to upload a `.pdf` file.

### 2. Use CURL or Postman

```bash
curl -X POST http://localhost:5000/upload-cv/ \
  -F "file=@/path/to/your/cv.pdf"
```

---

## Output Format

```json
{
  "cand_first_name": "John",
  "cand_last_name": "Doe",
  "contact_email": ["john.doe@example.com"],
  "contact_phone_number": "+21612345678",
  "contact_linkedin_url": "...",
  "contact_github_url": "...",
  "contact_portfolio_url": "...",
  "address_city": "Tunis",
  "cand_education": [...],
  "cand_self_reported_skills": [...],
  "cand_certifications_details": [...],
  "cand_professional_experience": [...]
}
```

---

## PDF Validation

The server ensures uploaded files are valid PDFs using:

* File extension check (`.pdf`)
* MIME-type validation with `python-magic`
* Byte-level sniffing to prevent spoofing

---

## File Structure

```
.
├── main.py                  # FastAPI application
├── api.py                   # Python functions used by the API routes
├── model.py                 # Handles conversion from/to MongoDB documents
├── schema.py                # Ensures strict validation and typing for the input
├── api_rest.py              # Defines FastAPI routes (@router.get, @router.post, etc.)
├── output/model-best/       # Trained spaCy model
├── Data/
│   ├── skills.csv           # Technical skill list
│   ├── soft_skills.csv      # Soft skill list
│   └── Certifications.csv   # Known certification names
├── requirements.txt         # Python dependencies
└── README.md
```