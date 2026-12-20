from pathlib import Path
from io import BytesIO

from pypdf import PdfReader
from docx import Document


def read_text_file(file_content: bytes) -> str:
    """Read text-based files."""

    try:
        return file_content.decode("utf-8")

    except UnicodeDecodeError:
        return file_content.decode("utf-8", errors="replace")


def read_pdf_file(file_content: bytes) -> str:
    """Extract text from PDF files."""

    pdf_file = BytesIO(file_content)
    reader = PdfReader(pdf_file)

    pages = []

    for page in reader.pages:
        text = page.extract_text()

        if text:
            pages.append(text)

    return "\n".join(pages)


def read_docx_file(file_content: bytes) -> str:
    """Extract text from Word documents."""

    docx_file = BytesIO(file_content)
    document = Document(docx_file)

    paragraphs = []

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            paragraphs.append(paragraph.text)

    return "\n".join(paragraphs)


def load_file(uploaded_file) -> dict:
    """
    Read an uploaded file and return its extracted content
    along with its original binary content.
    """

    file_name = uploaded_file.name
    extension = Path(file_name).suffix.lower()

    if file_name.lower() == ".env":
        extension = ".env"

    # Preserve original file bytes.
    file_content = uploaded_file.getvalue()

    if extension == ".pdf":
        extracted_text = read_pdf_file(file_content)

    elif extension == ".docx":
        extracted_text = read_docx_file(file_content)

    else:
        extracted_text = read_text_file(file_content)

    return {
        "file_name": file_name,
        "extension": extension,
        "content": extracted_text,
        "raw_content": file_content,
        "file_size": len(file_content),
        "character_count": len(extracted_text)
    }


def load_multiple_files(uploaded_files) -> list:
    """
    Read multiple uploaded files.
    """

    loaded_files = []

    for uploaded_file in uploaded_files:
        try:
            file_data = load_file(uploaded_file)
            loaded_files.append(file_data)

        except Exception as error:
            loaded_files.append({
                "file_name": uploaded_file.name,
                "error": str(error)
            })

    return loaded_files