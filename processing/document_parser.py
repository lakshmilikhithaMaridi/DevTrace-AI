from pathlib import Path
from io import BytesIO

from pypdf import PdfReader
from docx import Document


# --------------------------------------------------
# PDF PARSER
# --------------------------------------------------

def parse_pdf(file_content: bytes) -> dict:

    reader = PdfReader(BytesIO(file_content))

    pages = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text() or ""

        pages.append({
            "page": page_number,
            "content": text.strip()
        })

    return {
        "document_type": "PDF",
        "total_pages": len(pages),
        "sections": pages
    }


# --------------------------------------------------
# DOCX PARSER
# --------------------------------------------------

def parse_docx(file_content: bytes) -> dict:

    document = Document(BytesIO(file_content))

    sections = []

    for paragraph in document.paragraphs:

        text = paragraph.text.strip()

        if not text:
            continue

        style = paragraph.style.name

        sections.append({
            "type": "heading" if style.startswith("Heading") else "paragraph",
            "style": style,
            "content": text
        })

    return {
        "document_type": "DOCX",
        "total_sections": len(sections),
        "sections": sections
    }


# --------------------------------------------------
# MARKDOWN PARSER
# --------------------------------------------------

def parse_markdown(file_content: bytes) -> dict:

    text = file_content.decode(
        "utf-8",
        errors="replace"
    )

    lines = text.splitlines()

    sections = []

    current_heading = "Introduction"
    current_content = []

    for line in lines:

        stripped_line = line.strip()

        if stripped_line.startswith("#"):

            if current_content:

                sections.append({
                    "type": "section",
                    "heading": current_heading,
                    "content": "\n".join(current_content).strip()
                })

            current_heading = stripped_line.lstrip("#").strip()
            current_content = []

        else:

            current_content.append(line)

    if current_content:

        sections.append({
            "type": "section",
            "heading": current_heading,
            "content": "\n".join(current_content).strip()
        })

    sections = [
        section for section in sections
        if section["content"]
    ]

    return {
        "document_type": "MARKDOWN",
        "total_sections": len(sections),
        "sections": sections
    }


# --------------------------------------------------
# TEXT PARSER
# --------------------------------------------------

def parse_text(file_content: bytes, extension: str) -> dict:

    text = file_content.decode(
        "utf-8",
        errors="replace"
    )

    return {
        "document_type": extension.upper().replace(".", ""),
        "total_sections": 1 if text.strip() else 0,
        "sections": [{
            "type": "text",
            "content": text.strip()
        }]
    }


# --------------------------------------------------
# MAIN DOCUMENT PARSER
# --------------------------------------------------

def parse_document(file_name: str, file_content: bytes) -> dict:

    extension = Path(file_name).suffix.lower()

    try:

        if extension == ".pdf":
            return parse_pdf(file_content)

        elif extension == ".docx":
            return parse_docx(file_content)

        elif extension == ".md":
            return parse_markdown(file_content)

        elif extension == ".txt":
            return parse_text(file_content, extension)

        else:

            return {
                "error": f"Unsupported document format: {extension}"
            }

    except Exception as error:

        return {
            "error": str(error)
        }