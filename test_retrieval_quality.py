import retrieval.retrieval as retrieval


class MockCollection:

    def __init__(self, count=3, results=None):
        self.total_count = count
        self.results = results or {
            "ids": [["main.py::chunk_1"]],
            "documents": [["def greet(): return 'Hello'"]],
            "metadatas": [[{"file_name": "main.py"}]],
            "distances": [[0.2]]
        }
        self.query_arguments = None

    def count(self):
        return self.total_count

    def query(self, **kwargs):
        self.query_arguments = kwargs
        return self.results


def setup_mock(monkeypatch, count=3, results=None, embedding=None):

    mock_collection = MockCollection(count, results)

    monkeypatch.setattr(
        retrieval,
        "initialize_vector_store",
        lambda: mock_collection
    )

    monkeypatch.setattr(
        retrieval,
        "generate_embedding",
        lambda query: embedding if embedding is not None else [0.1, 0.2, 0.3]
    )

    return mock_collection


def test_retrieval_returns_results(monkeypatch):

    setup_mock(monkeypatch)

    results = retrieval.search_similar_chunks(
        "How does add_chunks store embeddings?"
    )

    assert results
    assert isinstance(results, list)


def test_retrieval_returns_list(monkeypatch):

    setup_mock(monkeypatch)

    results = retrieval.search_similar_chunks(
        "How does the vector database work?"
    )

    assert isinstance(results, list)


def test_retrieval_respects_top_k(monkeypatch):

    mock_collection = setup_mock(monkeypatch, count=10)

    retrieval.search_similar_chunks(
        "Explain the RAG pipeline.",
        top_k=3
    )

    assert mock_collection.query_arguments["n_results"] == 3


def test_retrieved_chunks_contain_required_fields(monkeypatch):

    setup_mock(monkeypatch)

    results = retrieval.search_similar_chunks(
        "How does semantic search work?"
    )

    assert len(results) > 0

    chunk = results[0]

    assert "chunk_id" in chunk
    assert "content" in chunk
    assert "metadata" in chunk
    assert "distance" in chunk
    assert "similarity" in chunk


def test_retrieved_chunk_metadata(monkeypatch):

    setup_mock(monkeypatch)

    results = retrieval.search_similar_chunks(
        "How does project indexing work?"
    )

    assert results
    assert isinstance(results[0]["metadata"], dict)


def test_similarity_calculation(monkeypatch):

    setup_mock(monkeypatch)

    results = retrieval.search_similar_chunks("Find Python code")

    assert results[0]["distance"] == 0.2
    assert abs(results[0]["similarity"] - 0.8) < 0.000001


def test_retrieval_handles_empty_query():

    results = retrieval.search_similar_chunks("")

    assert results == []


def test_retrieval_handles_whitespace_query():

    results = retrieval.search_similar_chunks("   ")

    assert results == []


def test_retrieval_handles_invalid_top_k():

    assert retrieval.search_similar_chunks("Python", top_k=0) == []
    assert retrieval.search_similar_chunks("Python", top_k=-1) == []


def test_retrieval_handles_empty_collection(monkeypatch):

    setup_mock(monkeypatch, count=0)

    results = retrieval.search_similar_chunks("Find Python code")

    assert results == []


def test_retrieval_handles_embedding_failure(monkeypatch):

    setup_mock(monkeypatch, embedding=[])

    results = retrieval.search_similar_chunks("Find Python code")

    assert results == []