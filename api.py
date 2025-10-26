"""
api.py
--------------
Contains core logic to extract structured information from resumes using a trained spaCy model.
"""
from collections import defaultdict
import os
import fitz
from tika import parser
import pdfplumber
import spacy
from spacy.matcher import PhraseMatcher
import re
from collections import defaultdict
import csv
from spacy.util import filter_spans


def extract_text(pdf_file_path,nlp):
  # Re-define text extraction functions within this cell or ensure they are defined above
  def extract_text_with_tika(pdf_path):
      parsed = parser.from_file(pdf_path)
      content = parsed.get("content", "")
      metadata = parsed.get("metadata", {})
      return content.strip(), metadata

  def extract_text_with_pymudf(fname):
      with fitz.open(fname) as doc:
          text = ""
          for page in doc:
              text += page.get_text()
      return text

  def extract_text_from_pdf(file_path):
      with pdfplumber.open(file_path) as pdf:
          return "\n".join(page.extract_text() or "" for page in pdf.pages)


  def evaluate_extraction(entities):
      label_count = defaultdict(int)
      for ent in entities:
          label_count[ent.label_] += 1
      num_unique_labels = len(label_count)
      total_entities = sum(label_count.values())
      return num_unique_labels, total_entities, label_count

  # Example usage
  # Use the correct PDF file path

  # Check if the file exists before proceeding
  if not os.path.exists(pdf_file_path):
      print(f"Error: PDF file not found at {pdf_file_path}")
  else:
      # Extract text using each method and process with nlp
      # Need to handle the tuple output of extract_text_with_tika
      tika_text, _ = extract_text_with_tika(pdf_file_path)
      tika_doc = nlp(tika_text)

      pymudf_text = extract_text_with_pymudf(pdf_file_path)
      pymudf_doc = nlp(pymudf_text)

      pdfplumber_text = extract_text_from_pdf(pdf_file_path)
      pdfplumber_doc = nlp(pdfplumber_text)

      # Evaluate extraction
      tika_score = evaluate_extraction(tika_doc.ents)
      pymudf_score = evaluate_extraction(pymudf_doc.ents)
      pdfplumber_score = evaluate_extraction(pdfplumber_doc.ents)

      # Choose the best
      best = max([("tika", tika_score), ("pymudf", pymudf_score), ("pdfplumber", pdfplumber_score)], key=lambda x: (x[1][0], x[1][1]))
      print(f"✔️ Best source: {best[0]} with {best[1][0]} unique labels and {best[1][1]} total entities")
            # Assign final doc based on the best source
      if best[0] == "tika":
          doc = tika_doc
          text = tika_text
      elif best[0] == "pymudf":
          doc = pymudf_doc
          text = pymudf_text
      else:
          doc = pdfplumber_doc
          text = pdfplumber_text
  return doc,text


###########################################################################



def process_cv_with_chunking(pdf_path: str, nlp_model=None, max_tokens: int = 512, overlap: int = 100):
    """
    Processes a CV PDF file using a spaCy model with token chunking and overlap
    to handle documents exceeding the model's maximum token limit.

    Extracts text from the PDF, processes it in chunks with the spaCy model,
    merges entities from overlapping chunks, and returns a spaCy Doc object
    with the merged entities.

    Args:
        pdf_path: The path to the CV PDF file.
        nlp_model: The loaded spaCy model. If None, it will attempt to load
                   '/content/drive/MyDrive/output/model-best'.
        max_tokens: The maximum number of tokens per chunk. Defaults to 512.
        overlap: The number of overlapping tokens between chunks. Defaults to 100.

    Returns:
        A spaCy Doc object for the original text with merged entities,
        or None if the PDF file is not found or text extraction fails.
    """
    # Load the spaCy model if not provided
    if nlp_model is None:
        try:
            nlp = load_spacy_model()
            print("spaCy model loaded.")
        except Exception as e:
            print(f"Error loading spaCy model: {e}")
            return None
    else:
        nlp = nlp_model

    # Extract text from PDF
    if not os.path.exists(pdf_path):
        print(f"Error: PDF file not found at {pdf_path}")
        return None

    doc , text = extract_text(pdf_path,nlp)

    # Token chunking logic with overlap
    chunks_with_indices = []
    start_token_index = 0
    while start_token_index < len(doc):
        end_token_index = min(start_token_index + max_tokens, len(doc))
        chunk_span = doc[start_token_index:end_token_index]
        chunks_with_indices.append((chunk_span.text, start_token_index, end_token_index))
        start_token_index = max(0, end_token_index - overlap)
        if end_token_index == len(doc):
            break

    # Process each chunk and extract entities with original character offsets
    entities_with_original_indices = []
    for chunk_text, original_start_token_index, original_end_token_index in chunks_with_indices:
        doc_chunk = nlp(chunk_text)
        original_chunk_span = doc[original_start_token_index:original_end_token_index]
        original_chunk_start_char = original_chunk_span.start_char

        for ent in doc_chunk.ents:
            original_ent_start_char = original_chunk_start_char + ent.start_char
            original_ent_end_char = original_chunk_start_char + ent.end_char
            entities_with_original_indices.append({
                "text": ent.text,
                "label": ent.label_,
                "start_char_original": original_ent_start_char,
                "end_char_original": original_ent_end_char
            })

    # Deduplicate entities
    unique_entities_set = set()
    final_entities = []
    for entity_info in entities_with_original_indices:
        key = (
            entity_info["text"],
            entity_info["label"],
            entity_info["start_char_original"],
            entity_info["end_char_original"]
        )
        if key not in unique_entities_set:
            unique_entities_set.add(key)
            final_entities.append(entity_info)

    # Merge overlapping entities with same label
    merged_entities = []
    final_entities.sort(key=lambda x: x["start_char_original"])
    for entity in final_entities:
        if not merged_entities or entity["start_char_original"] > merged_entities[-1]["end_char_original"]:
            merged_entities.append(entity)
        else:
            last = merged_entities[-1]
            if (entity["label"] == last["label"] and
                entity["start_char_original"] <= last["end_char_original"] + 1):
                if entity["end_char_original"] > last["end_char_original"]:
                    last["end_char_original"] = entity["end_char_original"]
            else:
                merged_entities.append(entity)

    # Create a new Doc and attach merged spans
    doc_merged_entities = nlp.make_doc(text)
    merged_spans = []
    dropped = 0

    for entity in merged_entities:
        span = doc_merged_entities.char_span(
            entity["start_char_original"],
            entity["end_char_original"],
            label=entity["label"],
            alignment_mode="contract"  # <-- 🧠 Critical fix!
        )
        if span is not None:
            merged_spans.append(span)
        else:
            dropped += 1
            print(f"[WARN] Could not create span for entity: {entity}")

    final_merged_spans = filter_spans(merged_spans)
    doc_merged_entities.ents = final_merged_spans

    print(f"[INFO] Final entity count: {len(final_merged_spans)} (Dropped: {dropped})")

    return doc_merged_entities






def load_certifications_from_csv(file_path):
    """
    Load certifications from a CSV file.
    The CSV should have a header with 'certification' column.
    """
    certifications = []
    try:
        with open(file_path, mode='r', encoding='utf-8') as csv_file:
            csv_reader = csv.DictReader(csv_file)
            for row in csv_reader:
                certifications.append(row['certification'])
    except FileNotFoundError:
        print(f"Error: File {file_path} not found.")
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
    return certifications





def load_skills_from_csv(file_path):
    skills = set()
    with open(file_path, encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)  # skip header
        for row in reader:
            skill = row[0].strip()
            if skill:
                skills.add(skill)
    return sorted(skills)

def extract_email(text):
    matches = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
    return matches if matches else ["Not found"]

def extract_phone(text):
    pattern = r'(?:\+216[\s\-]*)?(?:(?<!\d)(9\d[\s\-]?\d{3}[\s\-]?\d{3})(?!\d)|(?<!\d)(2\d[\s\-]?\d{3}[\s\-]?\d{3})(?!\d)|(?<!\d)(5\d[\s\-]?\d{3}[\s\-]?\d{3})(?!\d))'
    matches = re.findall(pattern, text)
    valid_numbers = []
    for tup in matches:
        for match in tup:
            if match:
                digits = re.sub(r'\D', '', match)
                if len(digits) == 8:
                    valid_numbers.append(f"+216{digits}")
    return list(set(valid_numbers)) if valid_numbers else ["Not found"]

def extract_para_links(file_path):
    parsed = parser.from_file(file_path)
    content = parsed.get("content", "")
    para_links = []
    if content:
        url_pattern = r'(https?://[^\s)>\]"\'\n]+)'
        urls = re.findall(url_pattern, content)
        seen = set()
        for url in urls:
            if url not in seen:
                seen.add(url)
                para_links.append({"text": url, "url": url})
    return para_links or [{"text": "Not found", "url": "Not found"}]



def load_spacy_model():
    """
    Load the spaCy model for NLP processing.
    This function attempts to load a pre-trained model from a specified path.
    If the model cannot be loaded, it raises an exception.
    """
    spacy_model_path = 'output/model-best'
    try:
        nlp = spacy.load(spacy_model_path)
        print("spaCy model loaded.")
        return nlp
    except Exception as e:
        print(f"Error loading spaCy model: {e}")
        raise



def extract_full_cv_info(file_path,nlp):
    skills_csv_path = 'Data/skills.csv'
    soft_skills_csv_path = 'Data/soft_skills.csv'
    certifications_list = load_certifications_from_csv('Data/Certifications.csv')
    spacy_model_path = 'output/model-best'
    

    def extract_link(links, keyword):
        for item in links:
            if keyword.lower() in item["url"].lower():
                return item["url"]
        return None

    def clean_city_name(location_str):
        if not location_str:
            return None
        if "," in location_str:
            return location_str.split(",")[-1].strip()
        if "tunisie" in location_str.lower() or "tunis" in location_str.lower():
            return "Tunis"
        return location_str.strip()

    def extract_phone_single(phone):
        if isinstance(phone, list) and phone:
            return phone[0]
        elif isinstance(phone, str):
            return phone
        return None

    def extract_all_date_ranges(text):
        patterns = [
            r'(?P<start_month>\w+)\s+(?P<start_day>\d{1,2}),\s*(?P<start_year>\d{4})\s*[-–]\s*(?P<end_month>\w+)\s+(?P<end_day>\d{1,2}),\s*(?P<end_year>\d{4}|Present)',
            r'(?P<start_month>\w+)\s*[-–]\s*(?P<end_month>\w+)\s+(?P<year>\d{4})',
            r'(?P<single_month>\w+)\s+(?P<single_year>\d{4})',
            r'(?<!\d)(?P<start_year>\d{4})\s*[-–]\s*(?P<end_year>\d{4})(?!\d)',
        ]
        all_matches = []
        for pattern in patterns:
            for match in re.finditer(pattern, text):
                d = match.groupdict()
                if 'start_year' in d and 'end_year' in d:
                    all_matches.append((
                        f"{d['start_year']}-01-01",
                        f"{d['end_year']}-01-01" if d['end_year'] != "Present" else None
                    ))
                elif 'start_month' in d and 'end_month' in d and 'year' in d:
                    all_matches.append((
                        f"{d['year']}-01-01",
                        f"{d['year']}-06-01"
                    ))
                elif 'single_month' in d and 'single_year' in d:
                    all_matches.append((
                        f"{d['single_year']}-01-01",
                        None
                    ))
        return all_matches
    nlp = nlp if nlp else spacy.load(spacy_model_path)
    doc_chunked = process_cv_with_chunking(file_path, nlp_model=nlp)
    if doc_chunked is None:
        print("Failed to process document with chunking.")
        return {}

    
    doc_full = extract_text(file_path,nlp)[0]

    technical_skills_set = set(s.lower() for s in load_skills_from_csv(skills_csv_path))
    soft_skills_set = set(s.lower() for s in load_skills_from_csv(soft_skills_csv_path))

    matcher_skills = PhraseMatcher(nlp.vocab, attr="LOWER")
    matcher_certs = PhraseMatcher(nlp.vocab, attr="LOWER")
    valid_certs = [c for c in certifications_list if c and c != ...]
    matcher_skills.add("SKILLS", [nlp.make_doc(s.lower()) for s in technical_skills_set.union(soft_skills_set)])
    matcher_certs.add("CERTIFICATION", [nlp.make_doc(c.lower()) for c in valid_certs])

    phrase_skills = {doc_chunked[start:end].text.strip().lower()
                     for _, start, end in matcher_skills(doc_chunked)}
    phrase_certs = {doc_chunked[start:end].text.strip()
                    for _, start, end in matcher_certs(doc_chunked)}

    chunked_entities = defaultdict(list)
    for ent in doc_chunked.ents:
        label = ent.label_.strip()
        value = ent.text.strip()
        if value and value not in chunked_entities[label]:
            chunked_entities[label].append(value)

    full_entities = defaultdict(list)
    for ent in doc_full.ents:
        label = ent.label_.strip()
        value = ent.text.strip()
        if value and value not in full_entities[label]:
            full_entities[label].append(value)

    ner_skills = set(s.lower() for s in chunked_entities.get("SKILLS", []))
    all_skills = ner_skills.union(phrase_skills)

    cand_self_reported_skills = []
    for skill in sorted(all_skills):
        skill_lower = skill.lower()
        if skill_lower in technical_skills_set:
            skill_type_code = "TECH"
            skill_type_label = "Technical Skill"
        elif skill_lower in soft_skills_set:
            skill_type_code = "SOFT"
            skill_type_label = "Soft Skill"
        else:
            skill_type_code = "UNKNOWN"
            skill_type_label = "Unknown Skill Type"

        cand_self_reported_skills.append({
            "skill_name": skill,
            "skill_type_code": skill_type_code,
            "skill_type_label": skill_type_label,
            "skill_level": 1,
            "skill_level_code": "BEG",
            "skill_level_label": "Beginner"
        })

    cand_certifications_details = []
    for cert in phrase_certs:
        cand_certifications_details.append({
            "name": cert,
            "issuer": infer_issuer(cert),
            "date_obtained": extract_cert_date(cert, doc_chunked.text),
            "verification_url": infer_verification_url(cert, doc_chunked.text)
        })

    date_ranges = extract_all_date_ranges(doc_chunked.text)

    cand_education = []
    if any(label in chunked_entities for label in ["COLLEGE NAME", "UNIVERSITY", "DEGREE"]):
        start, end = (date_ranges[0] if date_ranges else (None, None))
        edu = {
            "start_year": int(start.split("-")[0]) if start else None,
            "end_year": int(end.split("-")[0]) if end else None,
            "organization": (
                chunked_entities.get("COLLEGE NAME") or chunked_entities.get("UNIVERSITY") or [None]
            )[0],
            "diploma": chunked_entities.get("DEGREE", [None])[0],
            "specialty": None
        }
        cand_education.append(edu)

    titles = chunked_entities.get("DESIGNATION") or chunked_entities.get("WORKED AS", [])
    companies = chunked_entities.get("COMPANIES WORKED AT", [])
    max_len = max(len(titles), len(companies), 1)
    cand_professional_experience = []
    for i in range(max_len):
        start, end = (date_ranges[i] if i < len(date_ranges) else (None, None))
        exp = {
            "title": titles[i] if i < len(titles) else None,
            "company": companies[i] if i < len(companies) else None,
            "start_date": start,
            "end_date": end,
            "description": None,
            "skills_used": []
        }
        cand_professional_experience.append(exp)

    name_text = full_entities.get("NAME", [None])[0]
    cand_first_name, cand_last_name = None, None
    if name_text:
        name_parts = name_text.strip().split()
        if len(name_parts) == 1:
            cand_first_name = name_parts[0]
        elif len(name_parts) >= 2:
            cand_first_name = name_parts[0]
            cand_last_name = " ".join(name_parts[1:])

    address_city = clean_city_name(full_entities.get("LOCATION", [None])[0])
    contact_email = extract_email(doc_chunked.text) or chunked_entities.get("EMAIL ADDRESS", [])
    contact_email = list(set(contact_email)) if isinstance(contact_email, list) else contact_email

    contact_phone = extract_phone(doc_chunked.text) or chunked_entities.get("CONTACT", [])
    contact_phone = extract_phone_single(contact_phone)

    contact_linkedin = chunked_entities.get("LINKEDIN LINK", [None])[0]
    if contact_linkedin:
        contact_linkedin = contact_linkedin.replace("\n", "").strip()

    contact_hyper_links = extract_para_links(file_path)

    output = {
        "cand_first_name": cand_first_name,
        "cand_last_name": cand_last_name,
        "contact_email": contact_email,
        "contact_phone_number": str(contact_phone) if contact_phone else None,
        "contact_linkedin_url": extract_link(contact_hyper_links, "linkedin") or contact_linkedin,
        "contact_github_url": extract_link(contact_hyper_links, "github"),
        "contact_portfolio_url": extract_link(contact_hyper_links, "portfolio"),
        "address_city": address_city,
        "cand_education": cand_education,
        "cand_self_reported_skills": cand_self_reported_skills,
        "cand_certifications_details": cand_certifications_details,
        "cand_professional_experience": cand_professional_experience
    }

    return output









def parse_grad_year(text):
    if not text:
        return None
    match = re.search(r"(20\d{2}|19\d{2})", text)
    return int(match.group(1)) if match else None

def extract_cert_date(cert_text, full_text):
    pattern = re.escape(cert_text) + r".{0,100}?(\d{4}-\d{2}-\d{2})"
    match = re.search(pattern, full_text)
    return match.group(1) if match else None

def infer_issuer(cert_text):
    cert_text_lower = cert_text.lower()
    if "aws" in cert_text_lower:
        return "Amazon Web Services"
    elif "google" in cert_text_lower:
        return "Google"
    elif "microsoft" in cert_text_lower:
        return "Microsoft"
    elif "ibm" in cert_text_lower:
        return "IBM"
    return ""

def infer_verification_url(cert_text, full_text):
    pattern = re.escape(cert_text) + r".{0,150}(https?://[^\s)]+)"
    match = re.search(pattern, full_text)
    return match.group(1) if match else ""
