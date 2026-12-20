import numpy as np

from processing.embedding_generator import (
    generate_embedding,
    generate_embeddings,
    embed_chunks
)


class MockEmbeddingModel:

    def encode(self, texts, **kwargs):
        if isinstance(texts, str):
            return np.array([0.1, 0.2, 0.3])

        return np.array([
            [0.1, 0.2, 0.3]
            for _ in texts
        ])


def mock_model(monkeypatch):
    from processing import embedding_generator

    monkeypatch.setattr(
        embedding_generator,
        "load_embedding_model",
        lambda: MockEmbeddingModel()
    )


def test_single_text_embedding(monkeypatch):
    mock_model(monkeypatch)

    embedding = generate_embedding(
        "DevTrace AI analyzes software repositories."
    )

    assert isinstance(embedding, list)
    assert len(embedding) == 3


def test_multiple_text_embeddings(monkeypatch):
    mock_model(monkeypatch)

    texts = [
        "Python is a programming language.",
        "Machine learning uses data."
    ]

    embeddings = generate_embeddings(texts)

    assert len(embeddings) == 2
    assert all(len(embedding) == 3 for embedding in embeddings)


def test_document_chunk_embeddings(monkeypatch):
    mock_model(monkeypatch)

    chunks = [
        {
            "chunk_id": "chunk_1",
            "file_name": "main.py",
            "content": "def greet(name): return 'Hello ' + name"
        },
        {
            "chunk_id": "chunk_2",
            "file_name": "main.py",
            "content": "class Student: pass"
        }
    ]

    embedded_chunks = embed_chunks(chunks)

    assert len(embedded_chunks) == 2
    assert embedded_chunks[0]["chunk_id"] == "chunk_1"
    assert "embedding" in embedded_chunks[0]
    assert len(embedded_chunks[0]["embedding"]) == 3


def test_empty_text_embedding():
    assert generate_embedding("") == []
    assert generate_embedding("   ") == []


def test_empty_multiple_embeddings():
    assert generate_embeddings([]) == []


def test_empty_document_chunks():
    assert embed_chunks([]) == []


def test_chunks_with_empty_content(monkeypatch):
    mock_model(monkeypatch)

    chunks = [
        {
            "chunk_id": "chunk_1",
            "file_name": "main.py",
            "content": "print('Hello')"
        },
        {
            "chunk_id": "chunk_2",
            "file_name": "main.py",
            "content": "   "
        }
    ]

    embedded_chunks = embed_chunks(chunks)

    assert len(embedded_chunks) == 1
    assert embedded_chunks[0]["chunk_id"] == "chunk_1"
    assert "embedding" in embedded_chunks[0]


def test_original_chunks_remain_unchanged(monkeypatch):
    mock_model(monkeypatch)

    chunks = [
        {
            "chunk_id": "chunk_1",
            "file_name": "main.py",
            "content": "print('Hello')"
        }
    ]

    embed_chunks(chunks)

    assert "embedding" not in chunks[0]