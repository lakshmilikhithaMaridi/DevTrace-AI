import requests
import intelligence.llm_generator as llm_generator


class MockResponse:

    def __init__(self, content="This is a generated answer."):
        self.content = content

    def raise_for_status(self):
        pass

    def json(self):
        return {
            "message": {
                "content": self.content
            }
        }


def test_basic_llm_response(monkeypatch):

    monkeypatch.setattr(
        llm_generator.requests,
        "post",
        lambda *args, **kwargs: MockResponse()
    )

    answer = llm_generator.generate_answer(
        "What is Python?",
        "Python is a programming language."
    )

    assert isinstance(answer, str)
    assert answer == "This is a generated answer."


def test_code_understanding(monkeypatch):

    monkeypatch.setattr(
        llm_generator.requests,
        "post",
        lambda *args, **kwargs: MockResponse(
            "The function returns a greeting using the supplied name."
        )
    )

    context = """
    def greet(name):
        return "Hello " + name
    """

    answer = llm_generator.generate_answer(
        "What does this function do?",
        context
    )

    assert "greeting" in answer


def test_empty_question():

    answer = llm_generator.generate_answer("", "Some context")

    assert answer == "Please enter a valid question."


def test_whitespace_question():

    answer = llm_generator.generate_answer("   ", "Some context")

    assert answer == "Please enter a valid question."


def test_empty_context():

    answer = llm_generator.generate_answer("What is Python?", "")

    assert answer == "No relevant context was found."


def test_whitespace_context():

    answer = llm_generator.generate_answer("What is Python?", "   ")

    assert answer == "No relevant context was found."


def test_ollama_request_payload(monkeypatch):

    captured = {}

    def mock_post(url, json, timeout):

        captured["url"] = url
        captured["json"] = json
        captured["timeout"] = timeout

        return MockResponse()

    monkeypatch.setattr(
        llm_generator.requests,
        "post",
        mock_post
    )

    llm_generator.generate_answer(
        "Explain Python.",
        "Python is a programming language."
    )

    assert captured["url"] == llm_generator.OLLAMA_URL
    assert captured["json"]["model"] == llm_generator.MODEL_NAME
    assert captured["json"]["stream"] is False
    assert captured["timeout"] == 120

    messages = captured["json"]["messages"]

    assert messages[0]["role"] == "system"
    assert messages[1]["role"] == "user"
    assert "Explain Python." in messages[1]["content"]


def test_ollama_connection_error(monkeypatch):

    def mock_post(*args, **kwargs):
        raise requests.exceptions.ConnectionError()

    monkeypatch.setattr(
        llm_generator.requests,
        "post",
        mock_post
    )

    answer = llm_generator.generate_answer(
        "What is Python?",
        "Python is a programming language."
    )

    assert answer == "Unable to connect to Ollama. Check whether Ollama is running."


def test_ollama_timeout(monkeypatch):

    def mock_post(*args, **kwargs):
        raise requests.exceptions.Timeout()

    monkeypatch.setattr(
        llm_generator.requests,
        "post",
        mock_post
    )

    answer = llm_generator.generate_answer(
        "What is Python?",
        "Python is a programming language."
    )

    assert answer == "The LLM request timed out. Please try again."


def test_ollama_unexpected_error(monkeypatch):

    def mock_post(*args, **kwargs):
        raise ValueError("Unexpected response")

    monkeypatch.setattr(
        llm_generator.requests,
        "post",
        mock_post
    )

    answer = llm_generator.generate_answer(
        "What is Python?",
        "Python is a programming language."
    )

    assert answer == "LLM generation error: Unexpected response"