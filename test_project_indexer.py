import pytest

import processing.project_indexer as project_indexer


@pytest.fixture
def mock_indexing_pipeline(monkeypatch):
    """
    Mock the indexing pipeline dependencies
    to avoid modifying the real vector database.
    """

    calls = {
        "chunk_code": [],
        "parse_document": [],
        "chunk_document": [],
        "embed_chunks": [],
        "clear_vector_store": 0,
        "add_chunks": []
    }

    def mock_chunk_code(file_name, content):
        calls["chunk_code"].append((file_name, content))
        return [{"chunk_id": "code_1", "content": content}]

    def mock_parse_document(file_name, content):
        calls["parse_document"].append((file_name, content))
        return {"text": "Sample document content"}

    def mock_chunk_document(file_name, parsed_document):
        calls["chunk_document"].append((file_name, parsed_document))
        return [{"chunk_id": "doc_1", "content": "Sample document content"}]

    def mock_embed_chunks(chunks):
        calls["embed_chunks"].append(chunks)
        return [
            {**chunk, "embedding": [0.1, 0.2, 0.3]}
            for chunk in chunks
        ]

    def mock_clear_vector_store():
        calls["clear_vector_store"] += 1

    def mock_add_chunks(chunks):
        calls["add_chunks"].append(chunks)
        return len(chunks)

    monkeypatch.setattr(project_indexer, "chunk_code", mock_chunk_code)
    monkeypatch.setattr(project_indexer, "parse_document", mock_parse_document)
    monkeypatch.setattr(project_indexer, "chunk_document", mock_chunk_document)
    monkeypatch.setattr(project_indexer, "embed_chunks", mock_embed_chunks)
    monkeypatch.setattr(project_indexer, "clear_vector_store", mock_clear_vector_store)
    monkeypatch.setattr(project_indexer, "add_chunks", mock_add_chunks)

    return calls


def test_empty_project_files():
    result = project_indexer.index_project_files([])

    assert result["total_files"] == 0
    assert result["processed_files"] == 0
    assert result["skipped_files"] == 0
    assert result["total_chunks"] == 0
    assert result["stored_chunks"] == 0
    assert result["status"] == "No files available for indexing."


def test_successful_code_file_indexing(mock_indexing_pipeline):
    files = [
        {
            "file_name": "sample.py",
            "content": "print('Hello World')"
        }
    ]

    result = project_indexer.index_project_files(files)

    assert result["total_files"] == 1
    assert result["processed_files"] == 1
    assert result["skipped_files"] == 0
    assert result["total_chunks"] == 1
    assert result["stored_chunks"] == 1
    assert result["status"] == "Project indexed successfully!"


def test_code_file_bytes_are_decoded(mock_indexing_pipeline):
    files = [
        {
            "file_name": "sample.py",
            "content": b"print('Hello World')"
        }
    ]

    project_indexer.index_project_files(files)

    assert mock_indexing_pipeline["chunk_code"][0][1] == "print('Hello World')"


def test_successful_document_indexing(mock_indexing_pipeline):
    files = [
        {
            "file_name": "sample.txt",
            "content": "Sample document content"
        }
    ]

    result = project_indexer.index_project_files(files)

    assert result["processed_files"] == 1
    assert result["total_chunks"] == 1
    assert len(mock_indexing_pipeline["parse_document"]) == 1
    assert len(mock_indexing_pipeline["chunk_document"]) == 1


def test_document_string_is_converted_to_bytes(mock_indexing_pipeline):
    files = [
        {
            "file_name": "sample.txt",
            "content": "Sample content"
        }
    ]

    project_indexer.index_project_files(files)

    parsed_content = mock_indexing_pipeline["parse_document"][0][1]

    assert isinstance(parsed_content, bytes)
    assert parsed_content == b"Sample content"


def test_unsupported_file_is_skipped(mock_indexing_pipeline):
    files = [
        {
            "file_name": "sample.exe",
            "content": "Unsupported content"
        }
    ]

    result = project_indexer.index_project_files(files)

    assert result["processed_files"] == 0
    assert result["skipped_files"] == 1
    assert result["total_chunks"] == 0
    assert result["status"] == "No valid chunks generated."


def test_empty_file_is_skipped(mock_indexing_pipeline):
    files = [
        {
            "file_name": "empty.py",
            "content": ""
        }
    ]

    result = project_indexer.index_project_files(files)

    assert result["skipped_files"] == 1
    assert result["processed_files"] == 0


def test_embedding_generation_failure(mock_indexing_pipeline, monkeypatch):
    def fail_embedding(chunks):
        raise RuntimeError("Embedding service unavailable")

    monkeypatch.setattr(project_indexer, "embed_chunks", fail_embedding)

    files = [
        {
            "file_name": "sample.py",
            "content": "print('Hello')"
        }
    ]

    result = project_indexer.index_project_files(files)

    assert result["status"] == "Embedding generation failed."
    assert result["stored_chunks"] == 0
    assert "Embedding service unavailable" in result["errors"]


def test_empty_embeddings_are_handled(mock_indexing_pipeline, monkeypatch):
    monkeypatch.setattr(project_indexer, "embed_chunks", lambda chunks: [])

    files = [
        {
            "file_name": "sample.py",
            "content": "print('Hello')"
        }
    ]

    result = project_indexer.index_project_files(files)

    assert result["status"] == "No embeddings generated."
    assert result["stored_chunks"] == 0


def test_existing_vectors_are_cleared_by_default(mock_indexing_pipeline):
    files = [
        {
            "file_name": "sample.py",
            "content": "print('Hello')"
        }
    ]

    project_indexer.index_project_files(files)

    assert mock_indexing_pipeline["clear_vector_store"] == 1


def test_existing_vectors_are_not_cleared_when_disabled(mock_indexing_pipeline):
    files = [
        {
            "file_name": "sample.py",
            "content": "print('Hello')"
        }
    ]

    project_indexer.index_project_files(files, clear_existing=False)

    assert mock_indexing_pipeline["clear_vector_store"] == 0


def test_vector_storage_failure(mock_indexing_pipeline, monkeypatch):
    def fail_storage(chunks):
        raise RuntimeError("Database storage failed")

    monkeypatch.setattr(project_indexer, "add_chunks", fail_storage)

    files = [
        {
            "file_name": "sample.py",
            "content": "print('Hello')"
        }
    ]

    result = project_indexer.index_project_files(files)

    assert result["status"] == "Failed to store embeddings."
    assert result["stored_chunks"] == 0
    assert "Database storage failed" in result["errors"]


def test_multiple_files_are_processed(mock_indexing_pipeline):
    files = [
        {
            "file_name": "first.py",
            "content": "print('First')"
        },
        {
            "file_name": "second.py",
            "content": "print('Second')"
        }
    ]

    result = project_indexer.index_project_files(files)

    assert result["total_files"] == 2
    assert result["processed_files"] == 2
    assert result["total_chunks"] == 2
    assert result["stored_chunks"] == 2


def test_file_processing_error_is_recorded(mock_indexing_pipeline, monkeypatch):
    def fail_chunking(file_name, content):
        raise RuntimeError("Code parsing failed")

    monkeypatch.setattr(project_indexer, "chunk_code", fail_chunking)

    files = [
        {
            "file_name": "broken.py",
            "content": "invalid code"
        }
    ]

    result = project_indexer.index_project_files(files)

    assert result["skipped_files"] == 1
    assert result["processed_files"] == 0
    assert len(result["errors"]) == 1
    assert "Code parsing failed" in result["errors"][0]