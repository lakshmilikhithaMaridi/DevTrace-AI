from processing.embedding_generator import generate_embedding
from retrieval.vector_store import initialize_vector_store


# --------------------------------------------------
# SEARCH SIMILAR CHUNKS
# --------------------------------------------------

def search_similar_chunks(query: str, top_k: int = 5):

    if not query or not query.strip():
        return []

    if top_k <= 0:
        return []

    collection = initialize_vector_store()

    if collection.count() == 0:
        return []

    # Generate query embedding
    query_embedding = generate_embedding(query)

    if not query_embedding:
        return []

    # Search ChromaDB
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    retrieved_chunks = []

    for index in range(len(results["ids"][0])):

        distance = results["distances"][0][index]

        chunk = {
            "chunk_id": results["ids"][0][index],
            "content": results["documents"][0][index],
            "metadata": results["metadatas"][0][index],
            "distance": distance,
            "similarity": 1 - distance
        }

        retrieved_chunks.append(chunk)

    return retrieved_chunks