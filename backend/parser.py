import pdfplumber
import io

def extract_text_from_pdf(file_bytes: bytes) -> str:
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        pages = [page.extract_text() or "" for page in pdf.pages]
    return " ".join(pages).strip()

def extract_text_from_string(text: str) -> str:
    return text.strip()
