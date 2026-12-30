from pathlib import Path
from pypdf import PdfReader

BASE_DIR = Path(__file__).resolve().parent.parent
CV_DIR = BASE_DIR / "cvs"

CV_FILES = {
    "Data Scientist": CV_DIR / "data_scientist.pdf",
    "Data Analyst": CV_DIR / "data_analyst.pdf",
    "AI Engineer": CV_DIR / "ai_engineer.pdf",
}


def load_cv_texts():
    """Read all three CVs once, return {label: full text}."""
    texts = {}
    for label, path in CV_FILES.items():
        if not path.exists():
            print(f"Warning: {path.name} not found, skipping '{label}'")
            continue
        reader = PdfReader(str(path))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
        texts[label] = text.strip()
    return texts