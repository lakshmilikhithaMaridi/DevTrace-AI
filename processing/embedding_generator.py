from sentence_transformers import SentenceTransformer


# --------------------------------------------------
# MODEL CONFIGURATION
# --------------------------------------------------

MODEL_NAME = "all-MiniLM-L6-v2"

_model = None


# --------------------------------------------------
# LOAD EMBEDDING MODEL
# --------------------------------------------------

def load_embedding_model():
    global _model

    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)

    return _model


# --------------------------------------------------
# GENERATE EMBEDDING FOR SINGLE TEXT
# --------------------------------------------------

def generate_embedding(text: str) -> list:

    if not text or not text.strip():
        return []

    model = load_embedding_model()

    embedding = model.encode(
        text,
        convert_to_numpy=True
    )

    return embedding.tolist()


# --------------------------------------------------
# GENERATE EMBEDDINGS FOR MULTIPLE TEXTS
# --------------------------------------------------

def generate_embeddings(texts: list) -> list:

    if not texts:
        return []

    model = load_embedding_model()

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        show_progress_bar=False
    )

    return embeddings.tolist()


# --------------------------------------------------
# GENERATE EMBEDDINGS FOR DOCUMENT CHUNKS
# --------------------------------------------------

def embed_chunks(chunks: list) -> list:

    if not chunks:
        return []

    valid_chunks = [
        chunk for chunk in chunks
        if chunk.get("content", "").strip()
    ]

    if not valid_chunks:
        return []

    texts = [
        chunk["content"]
        for chunk in valid_chunks
    ]

    embeddings = generate_embeddings(texts)

    embedded_chunks = []

    for chunk, embedding in zip(valid_chunks, embeddings):

        chunk_data = chunk.copy()

        chunk_data["embedding"] = embedding

        embedded_chunks.append(chunk_data)

    return embedded_chunks