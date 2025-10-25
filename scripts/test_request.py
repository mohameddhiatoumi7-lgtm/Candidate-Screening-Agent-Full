import httpx, json

# create a tiny dummy PDF file
pdf_path = 'dummy_cv.pdf'
with open(pdf_path, 'wb') as f:
    # minimal valid PDF header and EOF
    f.write(b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n1 0 obj\n<< /Type /Catalog >>\nendobj\ntrailer\n<<>>\n%%EOF')

jobs = [{"title":"Software Engineer","company":"Acme","description":"Looking for Python developer","location":"Remote"}]

with open(pdf_path,'rb') as cvf:
    files = {
        'cv_file': ('dummy_cv.pdf', cvf, 'application/pdf'),
        'jobs_file': ('jobs.json', json.dumps(jobs), 'application/json')
    }
    try:
        r = httpx.post('http://127.0.0.1:8000/workflow/process_files', files=files, timeout=120.0)
        print('status', r.status_code)
        try:
            print(r.json())
        except Exception:
            print(r.text)
    except Exception as e:
        print('request error', e)
