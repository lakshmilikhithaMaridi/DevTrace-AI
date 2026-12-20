import requests


# --------------------------------------------------
# OLLAMA CONFIGURATION
# --------------------------------------------------

OLLAMA_URL = "http://localhost:11434/api/chat"

MODEL_NAME = "qwen2.5:3b"


# --------------------------------------------------
# GENERATE AI ANSWER
# --------------------------------------------------

def generate_answer(question: str, context: str) -> str:

    if not question or not question.strip():
        return "Please enter a valid question."

    if not context or not context.strip():
        return "No relevant context was found."

    # --------------------------------------------------
    # SYSTEM PROMPT
    # --------------------------------------------------

    system_prompt = """
    You are DevTrace AI, an intelligent codebase
    understanding assistant.

    STRICT SOURCE-CODE GROUNDING RULES:

    1. Answer using ONLY the retrieved context.

    2. Never assume functionality based on function names,
       variable names, filenames or comments alone.

    3. Always inspect the actual implementation before
       describing what a function does.

    4. A function name does not prove that functionality
       is implemented.

    5. IMPORTANT EXAMPLES:
       - A function named connect() does not prove that
         a database connection is established.
       - print("Database connected") only prints text.
         It does not establish a database connection.
       - Importing a library does not prove that it is used.
       - Calling a function does not prove that its intended
         operation was successfully performed.

    6. When explaining database functionality, verify
       actual connection logic and database operations.

    7. When explaining API functionality, verify actual
       API requests or endpoint implementations.

    8. For function questions, explain actual operations,
       parameters and return values.

    9. Never claim an operation succeeds without evidence
       in the retrieved implementation.

    10. Combine relevant information from multiple chunks.

    11. If information is missing or cannot be verified,
        explicitly say:
        "This information is not available in the
        retrieved source code."

    12. Clearly distinguish between:
        - What the code actually implements.
        - What the code appears intended to do.
        - What cannot be confirmed from the code.

    13. Never invent project details or functionality.

    14. Keep answers accurate, clear and concise.
    """

    user_prompt = f"""
    Context:
    {context}

    Question:
    {question}

    Answer using the provided context only.
    """

    try:

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "messages": [
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": user_prompt
                    }
                ],
                "stream": False,
                "keep_alive": "10m",
                "options": {
                    "temperature": 0.1,
                    "num_predict": 256,
                    "num_ctx": 4096
                }
            },
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        return result["message"]["content"].strip()

    except requests.exceptions.ConnectionError:

        return "Unable to connect to Ollama. Check whether Ollama is running."

    except requests.exceptions.Timeout:

        return "The LLM request timed out. Please try again."

    except Exception as error:

        return f"LLM generation error: {error}"