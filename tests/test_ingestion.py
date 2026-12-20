import pytest
import networkx as nx

from io import BytesIO
from zipfile import ZipFile

from ingestion.file_classifier import (
    classify_file,
    get_supported_extensions
)

from ingestion.file_loader import (
    read_text_file,
    load_file,
    load_multiple_files
)

from ingestion.folder_loader import load_folder
from ingestion.github_loader import (
    parse_github_url,
    load_github_repository
)
from ingestion.zip_loader import load_zip_file


class MockUploadedFile:

    def __init__(self, name, content):
        self.name = name
        self.content = content

    def getvalue(self):
        return self.content


class MockResponse:

    def __init__(self, status_code=200, data=None):
        self.status_code = status_code
        self.data = data or {}

    def json(self):
        return self.data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise Exception("HTTP error")


# FILE CLASSIFIER TESTS


def test_python_file_classification():
    result = classify_file("main.py")

    assert result["category"] == "Source Code"
    assert result["language"] == "Python"
    assert result["supported"] is True


def test_document_file_classification():
    result = classify_file("notes.pdf")

    assert result["category"] == "Documentation"
    assert result["analysis_type"] == "Text Extraction"


def test_configuration_file_classification():
    result = classify_file("config.json")

    assert result["category"] == "Configuration"
    assert result["supported"] is True


def test_web_file_classification():
    result = classify_file("index.html")

    assert result["category"] == "Web File"
    assert result["language"] == "HTML"


def test_sql_file_classification():
    result = classify_file("database.sql")

    assert result["category"] == "Database File"
    assert result["language"] == "SQL"


def test_unsupported_file_classification():
    result = classify_file("program.exe")

    assert result["category"] == "Unsupported"
    assert result["supported"] is False


def test_env_file_classification():
    result = classify_file(".env")

    assert result["extension"] == ".env"
    assert result["supported"] is True


def test_extension_detection_is_case_insensitive():
    result = classify_file("MAIN.PY")

    assert result["extension"] == ".py"
    assert result["supported"] is True


def test_supported_extensions_are_unique():
    extensions = get_supported_extensions()

    assert isinstance(extensions, list)
    assert len(extensions) == len(set(extensions))
    assert ".py" in extensions
    assert ".pdf" in extensions
    assert ".sql" in extensions


# FILE LOADER TESTS


def test_read_text_file():
    content = b"DevTrace AI project"

    result = read_text_file(content)

    assert result == "DevTrace AI project"


def test_read_text_file_with_invalid_utf8():
    content = b"Hello \xff World"

    result = read_text_file(content)

    assert isinstance(result, str)
    assert "Hello" in result


def test_load_text_file():
    uploaded_file = MockUploadedFile(
        "sample.txt",
        b"Sample document"
    )

    result = load_file(uploaded_file)

    assert result["file_name"] == "sample.txt"
    assert result["extension"] == ".txt"
    assert result["content"] == "Sample document"
    assert result["file_size"] == 15
    assert result["character_count"] == 15


def test_load_pdf_file(monkeypatch):
    monkeypatch.setattr(
        "ingestion.file_loader.read_pdf_file",
        lambda content: "Extracted PDF text"
    )

    uploaded_file = MockUploadedFile(
        "sample.pdf",
        b"PDF content"
    )

    result = load_file(uploaded_file)

    assert result["content"] == "Extracted PDF text"


def test_load_docx_file(monkeypatch):
    monkeypatch.setattr(
        "ingestion.file_loader.read_docx_file",
        lambda content: "Extracted Word text"
    )

    uploaded_file = MockUploadedFile(
        "sample.docx",
        b"DOCX content"
    )

    result = load_file(uploaded_file)

    assert result["content"] == "Extracted Word text"


def test_load_multiple_files():
    files = [
        MockUploadedFile("one.txt", b"First"),
        MockUploadedFile("two.txt", b"Second")
    ]

    result = load_multiple_files(files)

    assert len(result) == 2
    assert result[0]["content"] == "First"
    assert result[1]["content"] == "Second"


def test_load_multiple_files_handles_errors(monkeypatch):
    def fail_loading(uploaded_file):
        raise ValueError("Unable to load file")

    monkeypatch.setattr(
        "ingestion.file_loader.load_file",
        fail_loading
    )

    files = [
        MockUploadedFile("broken.txt", b"content")
    ]

    result = load_multiple_files(files)

    assert len(result) == 1
    assert "error" in result[0]
    assert "Unable to load file" in result[0]["error"]


# FOLDER LOADER TESTS


def test_load_folder(tmp_path):
    (tmp_path / "main.py").write_text(
        "print('Hello')",
        encoding="utf-8"
    )

    (tmp_path / "notes.txt").write_text(
        "Project notes",
        encoding="utf-8"
    )

    result = load_folder(str(tmp_path))

    assert len(result) == 2
    assert all("relative_path" in item for item in result)


def test_load_folder_ignores_unsupported_files(tmp_path):
    (tmp_path / "program.exe").write_text("binary")

    result = load_folder(str(tmp_path))

    assert result == []


def test_load_folder_ignores_venv_directory(tmp_path):
    venv_dir = tmp_path / "venv"
    venv_dir.mkdir()

    (venv_dir / "ignored.py").write_text("print('ignored')")

    result = load_folder(str(tmp_path))

    assert result == []


def test_load_folder_missing_path():
    with pytest.raises(FileNotFoundError):
        load_folder("nonexistent_folder_12345")


def test_load_folder_rejects_file_path(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("content")

    with pytest.raises(NotADirectoryError):
        load_folder(str(file_path))


# GITHUB LOADER TESTS


def test_parse_github_url():
    owner, repo = parse_github_url(
        "https://github.com/example/project"
    )

    assert owner == "example"
    assert repo == "project"


def test_parse_github_url_removes_git_suffix():
    owner, repo = parse_github_url(
        "https://github.com/example/project.git"
    )

    assert repo == "project"


def test_parse_invalid_github_url():
    with pytest.raises(ValueError):
        parse_github_url("https://invalid-site.com/project")


def test_load_github_repository(monkeypatch):
    import ingestion.github_loader as github_loader

    responses = [
        MockResponse(
            data={
                "tree": [
                    {
                        "type": "blob",
                        "path": "main.py",
                        "size": 100,
                        "url": "https://api.github.com/file/1"
                    }
                ]
            }
        ),
        MockResponse(
            data={
                "content": "cHJpbnQoJ0hlbGxvJyk="
            }
        )
    ]

    def mock_get(*args, **kwargs):
        return responses.pop(0)

    monkeypatch.setattr(github_loader.requests, "get", mock_get)

    result = load_github_repository(
        "https://github.com/example/project"
    )

    assert result["repository"] == "example/project"
    assert result["total_files"] == 1
    assert result["files"][0]["file_name"] == "main.py"
    assert result["files"][0]["content"] == "print('Hello')"


def test_github_repository_not_found(monkeypatch):
    import ingestion.github_loader as github_loader

    monkeypatch.setattr(
        github_loader.requests,
        "get",
        lambda *args, **kwargs: MockResponse(status_code=404)
    )

    with pytest.raises(ValueError, match="Repository not found"):
        load_github_repository(
            "https://github.com/example/missing"
        )


def test_github_truncated_repository(monkeypatch):
    import ingestion.github_loader as github_loader

    monkeypatch.setattr(
        github_loader.requests,
        "get",
        lambda *args, **kwargs: MockResponse(
            data={"truncated": True}
        )
    )

    with pytest.raises(ValueError, match="too large"):
        load_github_repository(
            "https://github.com/example/project"
        )


# ZIP LOADER TESTS


def create_zip_file(files):
    buffer = BytesIO()

    with ZipFile(buffer, "w") as zip_file:
        for file_name, content in files.items():
            zip_file.writestr(file_name, content)

    return buffer.getvalue()


def test_load_valid_zip_file():
    zip_content = create_zip_file({
        "main.py": "print('Hello')",
        "notes.txt": "Project documentation"
    })

    uploaded_file = MockUploadedFile(
        "project.zip",
        zip_content
    )

    result = load_zip_file(uploaded_file)

    assert result["zip_file_name"] == "project.zip"
    assert result["total_files"] == 2


def test_reject_non_zip_file():
    uploaded_file = MockUploadedFile(
        "project.txt",
        b"content"
    )

    with pytest.raises(ValueError, match="Only ZIP"):
        load_zip_file(uploaded_file)


def test_reject_invalid_zip_file():
    uploaded_file = MockUploadedFile(
        "broken.zip",
        b"not a valid zip"
    )

    with pytest.raises(ValueError, match="valid ZIP"):
        load_zip_file(uploaded_file)


def test_reject_unsafe_zip_path():
    zip_content = create_zip_file({
        "../outside.txt": "unsafe content"
    })

    uploaded_file = MockUploadedFile(
        "unsafe.zip",
        zip_content
    )

    with pytest.raises(ValueError, match="Unsafe ZIP"):
        load_zip_file(uploaded_file)