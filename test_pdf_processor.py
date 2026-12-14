from pathlib import Path

from pdf_processor import extract_pdf_text


def test_extract_pdf_text():
    pdf_path = Path(__file__).with_name("sample.pdf")

    text = extract_pdf_text(pdf_path)

    assert text == "Dummy PDF file"