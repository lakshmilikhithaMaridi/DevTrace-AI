import retrieval.vector_store as vector_store

from processing.embedding_generator import embed_chunks


class MockCollection:

    def __init__(self):
        self.stored_data = {}

    def upsert(self, ids, documents, embeddings, metadatas):

        for i in range(len(ids)):
            self.stored_data[ids[i]] = {
                "document": documents[i],
                "embedding": embeddings[i],
                "metadata": metadatas[i]
            }

    def count(self):
        return len(self.stored_data)


def test_initialize_vector_store():

    collection = vector_store.initialize_vector_store()

    assert collection is not None
    assert collection.name == vector_store.COLLECTION_NAME


def test_embedding_generation():

    chunks = [
        {
            "chunk_id": "pytest_embedding_1",
            "file_name": "main.py",
            "document_type": "Python",
            "content": "def greet(name): return 'Hello ' + name"
        }
    ]

    embedded_chunks = embed_chunks(chunks)

    assert len(embedded_chunks) == 1
    assert "embedding" in embedded_chunks[0]
    assert len(embedded_chunks[0]["embedding"]) > 0


def test_store_embeddings(monkeypatch):

    mock_collection = MockCollection()

    monkeypatch.setattr(
        vector_store,
        "collection",
        mock_collection
    )

    chunks = [
        {
            "chunk_id": "pytest_vector_1",
            "file_name": "main.py",
            "document_type": "Python",
            "content": "def greet(name): return 'Hello ' + name",
            "embedding": [0.1, 0.2, 0.3]
        }
    ]

    stored_count = vector_store.add_chunks(chunks)

    assert stored_count == 1
    assert len(mock_collection.stored_data) == 1

    stored_id = "main.py::pytest_vector_1"

    assert stored_id in mock_collection.stored_data
    assert mock_collection.stored_data[stored_id]["document"] == chunks[0]["content"]


def test_skip_invalid_chunks(monkeypatch):

    mock_collection = MockCollection()

    monkeypatch.setattr(
        vector_store,
        "collection",
        mock_collection
    )

    chunks = [
        {
            "chunk_id": "invalid_1",
            "file_name": "main.py",
            "content": "",
            "embedding": [0.1, 0.2]
        },
        {
            "chunk_id": "invalid_2",
            "file_name": "main.py",
            "content": "Valid content",
            "embedding": []
        }
    ]

    stored_count = vector_store.add_chunks(chunks)

    assert stored_count == 0
    assert len(mock_collection.stored_data) == 0


def test_empty_chunks(monkeypatch):

    mock_collection = MockCollection()

    monkeypatch.setattr(
        vector_store,
        "collection",
        mock_collection
    )

    assert vector_store.add_chunks([]) == 0


def test_collection_count(monkeypatch):

    mock_collection = MockCollection()

    monkeypatch.setattr(
        vector_store,
        "collection",
        mock_collection
    )

    assert vector_store.get_collection_count() == 0