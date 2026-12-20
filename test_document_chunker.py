import pytest

from processing.document_chunker import (
    chunk_document,
    split_text,
    generate_chunk_id
)


sample_document = {
    "document_type": "PDF",
    "total_pages": 2,
    "sections": [
        {
            "page": 1,
            "content": (
                "DevTrace AI is an advanced code analysis project. "
                "It uses artificial intelligence to understand source code. "
                "It supports multiple programming languages."
            )
        },
        {
            "page": 2,
            "content": (
                "The project includes code parsing, code chunking, "
                "document processing, embeddings, and RAG retrieval. "
                "These components help developers understand large projects."
            )
        }
    ]
}


def test_document_chunking():
    chunks = chunk_document(
        "sample.pdf",
        sample_document,
        chunk_size=15,
        overlap=5
    )

    assert len(chunks) > 0
    assert all(isinstance(chunk, dict) for chunk in chunks)


def test_chunk_structure():
    chunks = chunk_document(
        "sample.pdf",
        sample_document,
        chunk_size=15,
        overlap=5
    )

    required_keys = [
        "chunk_id",
        "file_name",
        "document_type",
        "chunk_index",
        "section_index",
        "content"
    ]

    for chunk in chunks:
        for key in required_keys:
            assert key in chunk


def test_metadata_preservation():
    chunks = chunk_document(
        "sample.pdf",
        sample_document,
        chunk_size=15,
        overlap=5
    )

    assert chunks[0]["file_name"] == "sample.pdf"
    assert chunks[0]["document_type"] == "PDF"
    assert chunks[0]["page"] == 1


def test_chunk_id_generation():
    chunk_id_1 = generate_chunk_id(
        "sample.pdf", 1, "DevTrace AI"
    )

    chunk_id_2 = generate_chunk_id(
        "sample.pdf", 1, "DevTrace AI"
    )

    assert chunk_id_1 == chunk_id_2
    assert len(chunk_id_1) == 32


def test_empty_document():
    empty_document = {
        "document_type": "TXT",
        "sections": []
    }

    chunks = chunk_document("empty.txt", empty_document)

    assert chunks == []


def test_invalid_document():
    invalid_document = {
        "error": "Unsupported document format"
    }

    chunks = chunk_document(
        "invalid.exe",
        invalid_document
    )

    assert chunks == []


def test_text_splitting_with_overlap():
    text = "one two three four five six seven eight"

    chunks = split_text(
        text,
        chunk_size=4,
        overlap=2
    )

    assert len(chunks) == 3
    assert chunks[0] == "one two three four"
    assert chunks[1] == "three four five six"
    assert chunks[2] == "five six seven eight"


def test_invalid_chunk_size():
    with pytest.raises(ValueError):
        split_text("sample text", 0, 0)


def test_invalid_overlap():
    with pytest.raises(ValueError):
        split_text("sample text", 5, 5)