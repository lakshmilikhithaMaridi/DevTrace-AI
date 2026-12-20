import intelligence.rag_pipeline as rag_pipeline


def mock_chunks():
    return [
        {
            "chunk_id": "chunk_1",
            "content": "def greet(): return 'Hello'",
            "metadata": {"file_name": "main.py"},
            "distance": 0.2,
            "similarity": 0.8
        },
        {
            "chunk_id": "chunk_2",
            "content": "def add(a, b): return a + b",
            "metadata": {"file_name": "utils.py"},
            "distance": 0.3,
            "similarity": 0.7
        }
    ]


def test_rag_pipeline_returns_dictionary(monkeypatch):

    monkeypatch.setattr(
        rag_pipeline,
        "search_similar_chunks",
        lambda question, top_k: mock_chunks()
    )

    monkeypatch.setattr(
        rag_pipeline,
        "generate_answer",
        lambda question, context: "This is a generated answer."
    )

    result = rag_pipeline.run_rag_pipeline("What is DevTrace AI?")

    assert isinstance(result, dict)


def test_rag_pipeline_returns_question(monkeypatch):

    monkeypatch.setattr(
        rag_pipeline,
        "search_similar_chunks",
        lambda question, top_k: mock_chunks()
    )

    monkeypatch.setattr(
        rag_pipeline,
        "generate_answer",
        lambda question, context: "Generated answer."
    )

    question = "What is DevTrace AI?"

    result = rag_pipeline.run_rag_pipeline(question)

    assert result["question"] == question


def test_rag_pipeline_returns_answer(monkeypatch):

    monkeypatch.setattr(
        rag_pipeline,
        "search_similar_chunks",
        lambda question, top_k: mock_chunks()
    )

    monkeypatch.setattr(
        rag_pipeline,
        "generate_answer",
        lambda question, context: "DevTrace AI is a code intelligence platform."
    )

    result = rag_pipeline.run_rag_pipeline("What is DevTrace AI?")

    assert "answer" in result
    assert isinstance(result["answer"], str)
    assert len(result["answer"]) > 0


def test_rag_pipeline_returns_retrieved_chunks(monkeypatch):

    chunks = mock_chunks()

    monkeypatch.setattr(
        rag_pipeline,
        "search_similar_chunks",
        lambda question, top_k: chunks
    )

    monkeypatch.setattr(
        rag_pipeline,
        "generate_answer",
        lambda question, context: "Generated answer."
    )

    result = rag_pipeline.run_rag_pipeline("Explain the project.")

    assert result["retrieved_chunks"] == chunks


def test_rag_pipeline_prepares_context_correctly(monkeypatch):

    captured_context = {}

    def mock_generate_answer(question, context):
        captured_context["context"] = context
        return "Generated answer."

    monkeypatch.setattr(
        rag_pipeline,
        "search_similar_chunks",
        lambda question, top_k: mock_chunks()
    )

    monkeypatch.setattr(
        rag_pipeline,
        "generate_answer",
        mock_generate_answer
    )

    rag_pipeline.run_rag_pipeline("Explain the code.")

    context = captured_context["context"]

    assert "main.py" in context
    assert "utils.py" in context
    assert "def greet()" in context
    assert "def add(a, b)" in context


def test_rag_pipeline_handles_empty_question(monkeypatch):

    result = rag_pipeline.run_rag_pipeline("")

    assert result["question"] == ""
    assert result["retrieved_chunks"] == []
    assert result["answer"] == "Please enter a valid question."


def test_rag_pipeline_handles_whitespace_question():

    result = rag_pipeline.run_rag_pipeline("   ")

    assert result["retrieved_chunks"] == []
    assert result["answer"] == "Please enter a valid question."


def test_rag_pipeline_handles_no_retrieved_chunks(monkeypatch):

    monkeypatch.setattr(
        rag_pipeline,
        "search_similar_chunks",
        lambda question, top_k: []
    )

    result = rag_pipeline.run_rag_pipeline("Explain DevTrace AI.")

    assert result["retrieved_chunks"] == []
    assert result["answer"] == "No relevant information found in the uploaded files."


def test_rag_pipeline_passes_top_k(monkeypatch):

    captured = {}

    def mock_search(question, top_k):
        captured["top_k"] = top_k
        return mock_chunks()

    monkeypatch.setattr(
        rag_pipeline,
        "search_similar_chunks",
        mock_search
    )

    monkeypatch.setattr(
        rag_pipeline,
        "generate_answer",
        lambda question, context: "Generated answer."
    )

    rag_pipeline.run_rag_pipeline("Explain the project.", top_k=3)

    assert captured["top_k"] == 3