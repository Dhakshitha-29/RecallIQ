"""Extract text from supported study files. Uploaded content is treated as untrusted data."""
from pathlib import Path
import re
import fitz
from pptx import Presentation
from docx import Document

MAX_FILE_MB = 20
SUPPORTED = {".pdf", ".pptx", ".docx", ".txt"}

def extract_text(uploaded_file):
    name = uploaded_file.name
    suffix = Path(name).suffix.lower()
    if suffix not in SUPPORTED:
        raise ValueError("Unsupported file type. Upload PDF, PPTX, DOCX, or TXT.")
    if uploaded_file.size > MAX_FILE_MB * 1024 * 1024:
        raise ValueError(f"File is larger than {MAX_FILE_MB} MB.")
    raw = uploaded_file.getvalue()
    if suffix == ".txt":
        text = raw.decode("utf-8-sig", errors="replace")
        return clean_text(text)
    if suffix == ".pdf":
        pages = []
        try:
            with fitz.open(stream=raw, filetype="pdf") as pdf:
                if pdf.is_encrypted:
                    raise ValueError("This PDF is encrypted. Please upload an unlocked copy.")
                for number, page in enumerate(pdf, start=1):
                    page_text = page.get_text("text")
                    if page_text.strip():
                        pages.append(f"[Page {number}]\n{page_text}")
        except ValueError:
            raise
        except Exception as exc:
            raise ValueError(f"Could not read PDF: {exc}") from exc
        return clean_text("\n\n".join(pages))
    if suffix in {".ppt", ".pptx"}:
        if suffix == ".ppt":
            raise ValueError("Legacy .ppt files are not supported directly. Save it as .pptx in PowerPoint and upload again.")
        try:
            import io
            presentation = Presentation(io.BytesIO(raw))
            slides = []
            for number, slide in enumerate(presentation.slides, start=1):
                lines = [shape.text for shape in slide.shapes if getattr(shape, "has_text_frame", False) and shape.text.strip()]
                if lines:
                    slides.append(f"[Slide {number}]\n" + "\n".join(lines))
            return clean_text("\n\n".join(slides))
        except Exception as exc:
            raise ValueError(f"Could not read PowerPoint: {exc}") from exc
    if suffix == ".docx":
        try:
            import io
            document = Document(io.BytesIO(raw))
            paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
            for table in document.tables:
                for row in table.rows:
                    paragraphs.append(" | ".join(cell.text for cell in row.cells))
            return clean_text("\n".join(paragraphs))
        except Exception as exc:
            raise ValueError(f"Could not read Word document: {exc}") from exc
    return ""

def clean_text(text):
    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def split_into_chunks(text, max_chars=12000):
    """Split at paragraph boundaries where possible, keeping page/slide labels."""
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks, current = [], ""
    for paragraph in paragraphs:
        if len(paragraph) > max_chars:
            if current:
                chunks.append(current)
                current = ""
            for start in range(0, len(paragraph), max_chars):
                chunks.append(paragraph[start:start + max_chars])
        elif len(current) + len(paragraph) + 2 > max_chars:
            chunks.append(current)
            current = paragraph
        else:
            current = f"{current}\n\n{paragraph}".strip()
    if current:
        chunks.append(current)
    return chunks
