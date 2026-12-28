import os
import magic

def is_pdf(file_bytes: bytes, filename: str,ALLOWED_MIME,ALLOWED_EXTENSION) -> bool:
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_EXTENSION:
        return False
    file_mime = magic.from_buffer(file_bytes[:2048], mime=True)
    return file_mime in ALLOWED_MIME