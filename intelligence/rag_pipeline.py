from retrieval.retrieval import search_similar_chunks
from intelligence.llm_generator import generate_answer


# --------------------------------------------------
# RAG PIPELINE
# --------------------------------------------------

def run_rag_pipeline(question: str, top_k: int = 5):

    if not question or not question.strip():
        return {
            "question": question,
            "retrieved_chunks": [],
            "answer": "Please enter a valid question."
        }

    # Step 1: Retrieve relevant chunks
    retrieved_chunks = search_similar_chunks(
        question,
        top_k=top_k
    )

    if not retrieved_chunks:
        return {
            "question": question,
            "retrieved_chunks": [],
            "answer": "No relevant information found in the uploaded files."
        }

    # Step 2: Prepare context
    context_parts = []

    for chunk in retrieved_chunks:

        file_name = chunk["metadata"].get(
            "file_name", "Unknown"
        )

        context_parts.append(
            f"File: {file_name}\n"
            f"Content:\n{chunk['content']}"
        )

    context = "\n\n".join(context_parts)

    # Step 3: Generate answer
    answer = generate_answer(
        question,
        context
    )

    # Step 4: Return results
    return {
        "question": question,
        "retrieved_chunks": retrieved_chunks,
        "answer": answer
    }