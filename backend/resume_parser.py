"""Turn PDF, DOCX and TXT bytes into plain text."""
import io
from pathlib import Path

import pdfplumber
from docx import Document
from PyPDF2 import PdfReader

from utils.helpers import validate_file


def _read_pdf(data):
    try:
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            return "\n".join(page.extract_text() or "" for page in pdf.pages)
    except Exception:
        reader = PdfReader(io.BytesIO(data))
        return "\n".join(page.extract_text() or "" for page in reader.pages)


def _read_docx(data):
    doc = Document(io.BytesIO(data))
    lines = [p.text for p in doc.paragraphs]
    for table in doc.tables:
        for row in table.rows:
            lines.append(" | ".join(cell.text for cell in row.cells))
    return "\n".join(lines)


def extract_text(filename, data):
    validate_file(filename, data)
    ext = Path(filename).suffix.lower()
    try:
        if ext == ".pdf":
            text = _read_pdf(data)
        elif ext == ".docx":
            text = _read_docx(data)
        else:
            text = data.decode("utf-8-sig", errors="replace")
    except Exception as error:
        raise ValueError(f"Could not read the file. It may be damaged or password protected ({type(error).__name__}).")
    if len(text.strip()) < 30:
        raise ValueError("No readable text found. Scanned image PDFs need OCR first.")
    return text
