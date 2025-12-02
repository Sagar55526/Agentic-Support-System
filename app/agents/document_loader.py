# app/agents/document_loader.py
import os
from typing import Optional

from docx import Document  # pip install python-docx

try:
    import PyPDF2  # pip install PyPDF2
except ImportError:
    PyPDF2 = None


def load_docx_text(path: str) -> str:
    doc = Document(path)
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    return "\n".join(paragraphs)


def load_pdf_text(path: str) -> str:
    if PyPDF2 is None:
        raise RuntimeError("PyPDF2 is not installed. Run: pip install PyPDF2")
    text_parts = []
    with open(path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            page_text = page.extract_text() or ""
            text_parts.append(page_text.strip())
    return "\n\n".join(text_parts)


def load_document_text(path: str) -> str:
    """
    Load text from .docx or .pdf.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"Document not found: {path}")

    ext = os.path.splitext(path)[1].lower()
    if ext == ".docx":
        return load_docx_text(path)
    elif ext == ".pdf":
        return load_pdf_text(path)
    else:
        raise ValueError(f"Unsupported file extension: {ext}")
