import os
from pathlib import Path
from io import BytesIO

from pypdf import PdfReader
from docx import Document

from processing.document_parser import parse_document
from ingestion.file_classifier import classify_file


DOCUMENT_EXTENSIONS = {
    ".pdf", ".docx", ".txt", ".md"
}

IGNORED_DIRECTORIES = {
    "venv",
    ".venv",
    "env",
    ".git",
    "__pycache__",
    ".pytest_cache",
    "node_modules",
    "chroma_db",
    ".mypy_cache",
    ".idea",
    ".vscode",
    "dist",
    "build"
}


def read_text_file(file_content: bytes) -> str:
    try:
        return file_content.decode("utf-8")
    except UnicodeDecodeError:
        return file_content.decode("utf-8", errors="replace")


def read_pdf_file(file_content: bytes) -> str:
    reader = PdfReader(BytesIO(file_content))

    pages = []

    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text)

    return "\n".join(pages)


def read_docx_file(file_content: bytes) -> str:
    document = Document(BytesIO(file_content))

    paragraphs = [
        paragraph.text
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]

    return "\n".join(paragraphs)


def get_parsed_text(parsed_document: dict) -> str:

    if not isinstance(parsed_document, dict):
        return ""

    if "error" in parsed_document:
        return ""

    extracted_sections = []

    for section in parsed_document.get("sections", []):

        content = section.get("content", "").strip()
        heading = section.get("heading", "").strip()

        if heading:
            content = f"{heading}\n{content}"

        if content:
            extracted_sections.append(content)

    return "\n".join(extracted_sections)


class LocalFile:

    def __init__(self, name, content):
        self.name = name
        self.content = content

    def getvalue(self):
        return self.content


def load_file(uploaded_file) -> dict:

    file_name = uploaded_file.name
    extension = Path(file_name).suffix.lower()

    if Path(file_name).name.lower() == ".env":
        extension = ".env"

    file_content = uploaded_file.getvalue()

    parsed_document = None

    if extension in DOCUMENT_EXTENSIONS:

        parsed_document = parse_document(
            file_name,
            file_content
        )

        extracted_text = get_parsed_text(parsed_document)

    else:
        extracted_text = read_text_file(file_content)

    return {
        "file_name": file_name,
        "extension": extension,
        "content": extracted_text,
        "raw_content": file_content,
        "parsed_document": parsed_document,
        "file_size": len(file_content),
        "character_count": len(extracted_text)
    }


def load_multiple_files(uploaded_files) -> list:

    loaded_files = []

    for uploaded_file in uploaded_files:

        try:
            loaded_files.append(load_file(uploaded_file))

        except Exception as error:
            loaded_files.append({
                "file_name": uploaded_file.name,
                "error": str(error)
            })

    return loaded_files


def load_folder(folder_path: str) -> list:

    root_path = Path(folder_path)

    if not root_path.exists():
        raise FileNotFoundError(
            f"Folder does not exist: {folder_path}"
        )

    if not root_path.is_dir():
        raise NotADirectoryError(
            f"Path is not a directory: {folder_path}"
        )

    loaded_files = []

    for current_root, directories, filenames in os.walk(root_path):

        directories[:] = [
            directory
            for directory in directories
            if directory.lower() not in IGNORED_DIRECTORIES
        ]

        for filename in filenames:

            file_path = Path(current_root) / filename
            relative_path = file_path.relative_to(root_path)

            classification = classify_file(filename)

            if not classification.get("supported", False):
                continue

            try:

                file_content = file_path.read_bytes()

                uploaded_file = LocalFile(
                    str(relative_path),
                    file_content
                )

                file_data = load_file(uploaded_file)

                file_data["relative_path"] = str(relative_path)
                file_data["category"] = classification["category"]
                file_data["language"] = classification.get("language")

                loaded_files.append(file_data)

            except Exception as error:

                loaded_files.append({
                    "file_name": str(relative_path),
                    "relative_path": str(relative_path),
                    "error": str(error)
                })

    return loaded_files