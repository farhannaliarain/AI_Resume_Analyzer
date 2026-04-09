"""
resume_parser.py - Handles reading and extracting text from PDF and DOCX files
"""

import os
from pathlib import Path


def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from a PDF file using pdfplumber (preferred) or PyPDF2 as fallback."""
    text = ""

    try:
        import pdfplumber
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        if text.strip():
            return text.strip()
    except Exception as e:
        print(f"[pdfplumber failed, trying PyPDF2]: {e}")

    try:
        import PyPDF2
        with open(file_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        raise RuntimeError(f"Failed to extract text from PDF: {e}")

    return text.strip()


def extract_text_from_docx(file_path: str) -> str:
    """Extract text from a DOCX file."""
    try:
        from docx import Document
        doc = Document(file_path)
        paragraphs = []

        for para in doc.paragraphs:
            if para.text.strip():
                paragraphs.append(para.text.strip())

        # Also extract text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        paragraphs.append(cell.text.strip())

        return "\n".join(paragraphs)
    except Exception as e:
        raise RuntimeError(f"Failed to extract text from DOCX: {e}")


def parse_resume(file_path: str) -> dict:
    """
    Parse a resume file (PDF or DOCX) and return structured data.

    Returns:
        dict with keys: 'raw_text', 'file_name', 'file_type', 'char_count', 'word_count'
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    extension = path.suffix.lower()

    if extension == ".pdf":
        raw_text = extract_text_from_pdf(file_path)
        file_type = "PDF"
    elif extension in (".docx", ".doc"):
        raw_text = extract_text_from_docx(file_path)
        file_type = "DOCX"
    else:
        raise ValueError(f"Unsupported file type: {extension}. Please use PDF or DOCX.")

    if not raw_text.strip():
        raise ValueError("Could not extract any text from the resume. The file may be empty or image-based.")

    return {
        "raw_text": raw_text,
        "file_name": path.name,
        "file_type": file_type,
        "char_count": len(raw_text),
        "word_count": len(raw_text.split()),
    }
