import retrieval.semantic_search as semantic_search


class MockCollection:

    def __init__(self, count=3):
        self.total_count = count
        self.query_arguments = None

    def count(self):
        return self.total_count

    def query(self, **kwargs):
        self.query_arguments = kwargs

        return {
            "documents": [["def greet(): return 'Hello'"]],
            "distances": [[0.1]],
            "metadatas": [[{"file_name": "main.py"}]]
        }


def test_basic_semantic_search(monkeypatch):

    mock_collection = MockCollection()

    monkeypatch.setattr(
        semantic_search,
        "initialize_vector_store",
        lambda: mock_collection
    )

    monkeypatch.setattr(
        semantic_search,
        "embed_chunks",
        lambda chunks: [{"embedding": [0.1, 0.2, 0.3]}]
    )

    results = semantic_search.search_similar_chunks(
        "How does the greet function work?"
    )

    assert isinstance(results, dict)
    assert "documents" in results


def test_retrieved_results_structure(monkeypatch):

    mock_collection = MockCollection()

    monkeypatch.setattr(
        semantic_search,
        "initialize_vector_store",
        lambda: mock_collection
    )

    monkeypatch.setattr(
        semantic_search,
        "embed_chunks",
        lambda chunks: [{"embedding": [0.1, 0.2, 0.3]}]
    )

    results = semantic_search.search_similar_chunks("Explain Python")

    assert "documents" in results
    assert "distances" in results
    assert "metadatas" in results


def test_retrieved_documents_format(monkeypatch):

    mock_collection = MockCollection()

    monkeypatch.setattr(
        semantic_search,
        "initialize_vector_store",
        lambda: mock_collection
    )

    monkeypatch.setattr(
        semantic_search,
        "embed_chunks",
        lambda chunks: [{"embedding": [0.1, 0.2, 0.3]}]
    )

    results = semantic_search.search_similar_chunks("Find Python code")

    assert isinstance(results["documents"], list)
    assert isinstance(results["distances"], list)
    assert isinstance(results["metadatas"], list)


def test_empty_query():

    results = semantic_search.search_similar_chunks("")

    assert results == []


def test_whitespace_query():

    results = semantic_search.search_similar_chunks("   ")

    assert results == []


def test_embedding_failure_returns_empty(monkeypatch):

    monkeypatch.setattr(
        semantic_search,
        "initialize_vector_store",
        lambda: MockCollection()
    )

    monkeypatch.setattr(
        semantic_search,
        "embed_chunks",
        lambda chunks: []
    )

    results = semantic_search.search_similar_chunks("Explain Python")

    assert results == []


def test_top_k_limit(monkeypatch):

    mock_collection = MockCollection(count=3)

    monkeypatch.setattr(
        semantic_search,
        "initialize_vector_store",
        lambda: mock_collection
    )

    monkeypatch.setattr(
        semantic_search,
        "embed_chunks",
        lambda chunks: [{"embedding": [0.1, 0.2, 0.3]}]
    )

    semantic_search.search_similar_chunks(
        "Find relevant code",
        top_k=10
    )

    assert mock_collection.query_arguments["n_results"] == 3