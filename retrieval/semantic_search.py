from processing.embedding_generator import embed_chunks
from retrieval.vector_store import initialize_vector_store


# --------------------------------------------------
# SEMANTIC SEARCH
# --------------------------------------------------

def search_similar_chunks(query, top_k=5):

    if not query or not query.strip():
        return []

    collection = initialize_vector_store()

    # Generate query embedding
    query_chunk = [{
        "chunk_id": "search_query",
        "content": query
    }]

    embedded_query = embed_chunks(query_chunk)

    if not embedded_query:
        return []

    query_embedding = embedded_query[0]["embedding"]

    # Search vector database
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count())
    )

    return results