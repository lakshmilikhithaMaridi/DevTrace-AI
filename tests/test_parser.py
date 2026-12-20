import pytest
from io import BytesIO
from docx import Document

from processing.code_parser import (
    parse_code,
    parse_python_code,
    parse_tree_sitter_code,
    create_empty_result,
    get_node_name,
)

from processing.document_parser import (
    parse_document,
    parse_pdf,
    parse_docx,
    parse_markdown,
    parse_text,
)


# ==========================================================
# CODE PARSER TESTS
# ==========================================================

def test_create_empty_result():

    result = create_empty_result("Python")

    assert result["language"] == "Python"
    assert result["functions"] == []
    assert result["classes"] == []
    assert result["success"] is False
    assert result["error"] is None


def test_parse_python_function():

    code = """
def greet():
    return "Hello"
"""

    result = parse_python_code(code)

    assert result["success"] is True
    assert result["language"] == "Python"
    assert result["functions"][0]["name"] == "greet"


def test_parse_python_class():

    code = """
class Student:
    pass
"""

    result = parse_python_code(code)

    assert result["success"] is True
    assert result["classes"][0]["name"] == "Student"


def test_parse_python_method():

    code = """
class Student:
    def study(self):
        pass
"""

    result = parse_python_code(code)

    assert result["methods"][0]["name"] == "study"


def test_parse_python_nested_function():

    code = """
def outer():
    def inner():
        pass
"""

    result = parse_python_code(code)

    assert result["functions"][0]["name"] == "outer"
    assert result["nested_functions"][0]["name"] == "inner"


def test_parse_python_async_function():

    code = """
async def fetch_data():
    pass
"""

    result = parse_python_code(code)

    assert result["success"] is True
    assert result["functions"][0]["name"] == "fetch_data"


def test_parse_python_imports():

    code = """
import os
import sys
from pathlib import Path
"""

    result = parse_python_code(code)

    assert result["success"] is True
    assert result["imports"] == ["os", "pathlib", "sys"]


def test_parse_python_duplicate_imports():

    code = """
import os
import os
"""

    result = parse_python_code(code)

    assert result["imports"] == ["os"]


def test_parse_python_invalid_syntax():

    code = """
def broken(
"""

    result = parse_python_code(code)

    assert result["success"] is False
    assert result["error"] is not None
    assert result["functions"] == []


def test_parse_python_empty_code():

    result = parse_python_code("")

    assert result["success"] is True
    assert result["functions"] == []
    assert result["classes"] == []


def test_parse_code_python_extension():

    result = parse_code("main.py", "def hello(): pass")

    assert result["language"] == "Python"
    assert result["success"] is True


def test_parse_code_unsupported_extension():

    result = parse_code("main.xyz", "some code")

    assert result["language"] == "Unknown"
    assert result["success"] is False
    assert result["error"] == "Unsupported programming language."


def test_parse_tree_sitter_java():

    code = """
public class Student {
    public void study() {
    }
}
"""

    result = parse_tree_sitter_code(code, "java")

    assert result["success"] is True
    assert any(
        item["name"] == "Student"
        for item in result["classes"]
    )
    assert any(
        item["name"] == "study"
        for item in result["methods"]
    )


def test_parse_tree_sitter_javascript():

    code = """
function greet() {
    return "Hello";
}
"""

    result = parse_tree_sitter_code(code, "javascript")

    assert result["success"] is True
    assert any(
        item["name"] == "greet"
        for item in result["functions"]
    )


def test_parse_tree_sitter_invalid_language():

    result = parse_tree_sitter_code(
        "some code",
        "invalid_language"
    )

    assert result["success"] is False
    assert result["error"] is not None


# ==========================================================
# DOCUMENT PARSER TESTS
# ==========================================================

def test_parse_markdown():

    content = b"""
# Introduction

This is an introduction.

# Features

This is a feature section.
"""

    result = parse_markdown(content)

    assert result["document_type"] == "MARKDOWN"
    assert result["total_sections"] == 2
    assert result["sections"][0]["heading"] == "Introduction"
    assert result["sections"][1]["heading"] == "Features"


def test_parse_markdown_without_heading():

    content = b"This is plain markdown content."

    result = parse_markdown(content)

    assert result["total_sections"] == 1
    assert result["sections"][0]["heading"] == "Introduction"


def test_parse_markdown_empty_content():

    result = parse_markdown(b"")

    assert result["total_sections"] == 0
    assert result["sections"] == []


def test_parse_markdown_ignores_empty_sections():

    content = b"""
# Introduction

# Features

Feature details.
"""

    result = parse_markdown(content)

    assert result["total_sections"] == 1
    assert result["sections"][0]["heading"] == "Features"


def test_parse_text():

    content = b"Hello DevTrace AI"

    result = parse_text(content, ".txt")

    assert result["document_type"] == "TXT"
    assert result["total_sections"] == 1
    assert result["sections"][0]["content"] == "Hello DevTrace AI"


def test_parse_text_empty_content():

    result = parse_text(b"   ", ".txt")

    assert result["total_sections"] == 0


def test_parse_text_invalid_utf8():

    content = b"Hello\xffWorld"

    result = parse_text(content, ".txt")

    assert result["document_type"] == "TXT"
    assert "\ufffd" in result["sections"][0]["content"]


def test_parse_docx():

    document = Document()

    document.add_heading("Introduction", level=1)
    document.add_paragraph("Welcome to DevTrace AI.")

    buffer = BytesIO()
    document.save(buffer)

    result = parse_docx(buffer.getvalue())

    assert result["document_type"] == "DOCX"
    assert result["total_sections"] == 2
    assert result["sections"][0]["type"] == "heading"
    assert result["sections"][1]["type"] == "paragraph"


def test_parse_docx_ignores_empty_paragraphs():

    document = Document()

    document.add_paragraph("")
    document.add_paragraph("Valid content")

    buffer = BytesIO()
    document.save(buffer)

    result = parse_docx(buffer.getvalue())

    assert result["total_sections"] == 1


def test_parse_document_markdown():

    result = parse_document(
        "README.md",
        b"# DevTrace AI\n\nProject description."
    )

    assert result["document_type"] == "MARKDOWN"
    assert result["total_sections"] == 1


def test_parse_document_text():

    result = parse_document(
        "notes.txt",
        b"Testing document parser"
    )

    assert result["document_type"] == "TXT"
    assert result["total_sections"] == 1


def test_parse_document_unsupported_format():

    result = parse_document(
        "data.xlsx",
        b"sample content"
    )

    assert "error" in result
    assert "Unsupported document format" in result["error"]


def test_parse_document_invalid_pdf():

    result = parse_document(
        "invalid.pdf",
        b"not a valid pdf"
    )

    assert "error" in result


def test_parse_document_invalid_docx():

    result = parse_document(
        "invalid.docx",
        b"not a valid docx"
    )

    assert "error" in result


def test_parse_pdf():

    class MockPage:

        def extract_text(self):
            return "DevTrace AI PDF content"

    class MockReader:

        def __init__(self, file_object):
            self.pages = [MockPage(), MockPage()]

    import processing.document_parser as document_parser

    original_reader = document_parser.PdfReader

    try:
        document_parser.PdfReader = MockReader

        result = parse_pdf(b"sample pdf")

        assert result["document_type"] == "PDF"
        assert result["total_pages"] == 2
        assert result["sections"][0]["page"] == 1
        assert result["sections"][1]["page"] == 2
        assert result["sections"][0]["content"] == "DevTrace AI PDF content"

    finally:
        document_parser.PdfReader = original_reader