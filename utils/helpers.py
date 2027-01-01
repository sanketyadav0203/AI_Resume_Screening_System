"""Settings and small shared functions."""
import re
from pathlib import Path

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}
MAX_FILE_MB = 5


def validate_file(filename, data):
    """Raise ValueError if the file cannot be accepted."""
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError("Unsupported format. Use PDF, DOCX or TXT.")
    if not data:
        raise ValueError("The file is empty.")
    if len(data) > MAX_FILE_MB * 1024 * 1024:
        raise ValueError(f"The file is larger than {MAX_FILE_MB} MB.")


def safe_cell(value):
    """Stop spreadsheet programs from running resume text as a formula."""
    if isinstance(value, str) and re.match(r"^\s*([=@]|[+\-](?![\d ]))", value):
        return "'" + value
    return value
