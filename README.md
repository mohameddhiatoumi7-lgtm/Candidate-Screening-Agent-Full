# CV Parsing API (FastAPI Version)

This is a FastAPI-based backend API that allows users to upload CVs in PDF format. The application processes the uploaded file and extracts structured information such as name, email, skills, education, and experience using advanced NLP techniques, including a fine-tuned spaCy NER model.

## Features
- Upload CVs in PDF format
- Extract structured data (name, email, phone, skills, certifications, experience, education, etc.)
- Return results in structured JSON format
- PDF validation (extension & MIME-type check)
- Swagger UI for testing and documentation
- Loads spaCy model once for performance
- Utilizes a custom fine-tuned spaCy NER model (based on RoBERTa transformer) for entity recognition
- Hybrid extraction approach: Combines transformer-based NER with rule-based regex for improved accuracy

---
## Technologies Used
- Python 3.9+
- FastAPI
- spaCy (custom fine-tuned model based on `roberta-base` transformer for NER)
- Apache Tika for PDF text extraction
- python-magic for MIME-type validation
- pdfplumber for PDF parsing in custom regex components
- Swagger UI (auto-generated)
- Additional libraries: Transformers, PyResparser (for baseline comparisons), Regex for rule-based enhancements

---
## Model Training and Customization
The core of this API is a custom spaCy NER (Named Entity Recognition) model fine-tuned on a labeled dataset of 1014 CVs sourced from LinkedIn profiles. The model recognizes entities such as `NAME`, `EMAIL ADDRESS`, `CONTACT`, `LINKEDIN LINK`, `LOCATION`, `SKILLS`, `CERTIFICATION`, `LANGUAGE`, `AWARDS`, `DESIGNATION`, `DEGREE`, `UNIVERSITY`, `COLLEGE NAME`, `YEAR OF GRADUATION`, `YEARS OF EXPERIENCE`, `WORKED AS`, and `COMPANIES WORKED AT`.

### Training Details
- **Base Model**: (spaCy transformer with RoBERTa-base)
- **Dataset**: Annotated JSON data (`dataset.json`) with 1014 CV entries, focusing on diverse IT engineering fields.
- **Training Process**:
  - Data preparation: Converted annotations to spaCy's `DocBin` format.
  - Model Configuration: Used `spacy-transformers` for GPU-accelerated training.
  - Evaluation: Achieved ~90% F1-score for entity extraction, with ~95% accuracy on skills via `PhraseMatcher`.
  - Hybrid Enhancements: Integrated rule-based regex for fields like email, phone, and experience durations to handle edge cases.
- **Comparisons**: The notebook evaluates this model against PyResparser (rule-based) and a custom regex parser, recommending the hybrid spaCy approach for its adaptability and robustness.

For full details on model training, data exploration, and evaluations:
- Refer to the Jupyter notebook: `notebooks/CV_ParsingV1.ipynb`
- Labeled data is available in: `docs/dataset.json`

This model is stored in `output/model-best/` and loaded at runtime for efficient inference.

---
## Setup Instructions
### 1. Clone the Repository
```bash
git clone https://github.com/b-and-ai/careersbang_anj.git
cd careersbang_anj
```
### 2. Create a Virtual Environment
```bash
python -m venv venv
source venv/bin/activate # On Windows: venv\Scripts\activate
```
### 3. Install Dependencies
```bash
pip install -r requirements.txt
```
### 4. Use the Fine-Tuned spaCy Model
The custom model (fine-tuned as described in the notebook) should be placed in:
```
output/model-best/
```
If retraining is needed, run the notebook in `notebooks/` with the labeled data from `docs/`.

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
├── main.py # FastAPI application
├── api.py # Python functions used by the API routes
├── model.py # Handles conversion from/to MongoDB documents
├── schema.py # Ensures strict validation and typing for the input
├── api_rest.py # Defines FastAPI routes (@router.get, @router.post, etc.)
├── output/model-best/ # Trained spaCy model
├── Data/
│ ├── skills.csv # Technical skill list
│ ├── soft_skills.csv # Soft skill list
│ └── Certifications.csv # Known certification names
├── notebooks/
│ └── CV_ParsingV1.ipynb # Jupyter notebook for model training, data exploration, and evaluations
├── docs/
│ └── dataset.json # Labeled CV data used for training (1014 annotated entries)
├── requirements.txt # Python dependencies
└── README.md
```

---
## Contributing
- To retrain the model: Use the notebook in `notebooks/` with updated data from `docs/`.
- For issues or enhancements: Open a pull request or issue on GitHub.