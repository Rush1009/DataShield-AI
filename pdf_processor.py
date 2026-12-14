from pypdf import PdfReader


def extract_pdf_text(pdf_file):
    """Extract text from a PDF document."""

    reader = PdfReader(pdf_file)
    pages = []

    for page in reader.pages:
        text = page.extract_text() or ""
        pages.append(text)

    return "\n".join(pages).strip()