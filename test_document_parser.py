from io import BytesIO

from docx import Document
from reportlab.pdfgen import canvas

from processing.document_parser import parse_document


def create_pdf():
    pdf_buffer = BytesIO()

    pdf = canvas.Canvas(pdf_buffer)
    pdf.drawString(100, 750, "DevTrace AI")
    pdf.drawString(100, 720, "Testing PDF document extraction.")
    pdf.save()

    return pdf_buffer.getvalue()


def create_docx():
    docx_buffer = BytesIO()

    doc = Document()
    doc.add_heading("DevTrace AI", level=1)
    doc.add_paragraph("An AI-powered code analysis tool.")

    doc.save(docx_buffer)

    return docx_buffer.getvalue()


def test_pdf_parsing():
    pdf_content = create_pdf()

    result = parse_document("sample.pdf", pdf_content)

    assert result["document_type"] == "PDF"
    assert result["total_pages"] == 1
    assert len(result["sections"]) == 1
    assert "DevTrace AI" in result["sections"][0]["content"]


def test_txt_parsing():
    txt_content = b"DevTrace AI is a code analysis and RAG project."

    result = parse_document("sample.txt", txt_content)

    assert result["document_type"] == "TXT"
    assert result["total_sections"] == 1
    assert "DevTrace AI" in result["sections"][0]["content"]


def test_markdown_parsing():
    md_content = (
        b"# DevTrace AI\n\n"
        b"An AI-powered code analysis tool."
    )

    result = parse_document("sample.md", md_content)

    assert result["document_type"] == "MARKDOWN"
    assert result["total_sections"] == 1
    assert result["sections"][0]["heading"] == "DevTrace AI"
    assert "AI-powered code analysis" in result["sections"][0]["content"]


def test_docx_parsing():
    docx_content = create_docx()

    result = parse_document("sample.docx", docx_content)

    assert result["document_type"] == "DOCX"
    assert result["total_sections"] == 2
    assert "DevTrace AI" in result["sections"][0]["content"]
    assert result["sections"][0]["type"] == "heading"
    assert result["sections"][1]["type"] == "paragraph"


def test_unsupported_file():
    result = parse_document("sample.exe", b"test")

    assert "error" in result
    assert "Unsupported document format" in result["error"]


def test_invalid_pdf():
    result = parse_document("invalid.pdf", b"invalid PDF content")

    assert "error" in result


def test_empty_text_file():
    result = parse_document("empty.txt", b"")

    assert result["document_type"] == "TXT"
    assert result["total_sections"] == 0
    assert result["sections"][0]["content"] == ""