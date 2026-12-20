import chromadb
from pathlib import Path


# --------------------------------------------------
# DATABASE CONFIGURATION
# --------------------------------------------------

DB_PATH = Path("workspace/chroma_db")
COLLECTION_NAME = "devtrace_embeddings"

client = None
collection = None


# --------------------------------------------------
# INITIALIZE VECTOR DATABASE
# --------------------------------------------------

def initialize_vector_store():

    global client, collection

    DB_PATH.mkdir(parents=True, exist_ok=True)

    # Reuse existing persistent client.
    if client is None:

        client = chromadb.PersistentClient(
            path=str(DB_PATH)
        )

    # Reuse existing collection.
    if collection is None:

        collection = client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"}
        )

    return collection


# --------------------------------------------------
# ADD EMBEDDED CHUNKS
# --------------------------------------------------

def add_chunks(embedded_chunks):

    global collection

    if not embedded_chunks:
        return 0

    if collection is None:
        initialize_vector_store()

    ids = []
    documents = []
    embeddings = []
    metadatas = []

    for chunk in embedded_chunks:

        if not chunk.get("content") or not chunk.get("embedding"):
            continue

        chunk_id = str(chunk["chunk_id"])
        file_name = str(chunk.get("file_name", "unknown"))

        unique_id = f"{file_name}::{chunk_id}"

        ids.append(unique_id)
        documents.append(chunk["content"])
        embeddings.append(chunk["embedding"])

        metadata = {
            key: value
            for key, value in chunk.items()
            if key not in ["content", "embedding"]
            and isinstance(value, (str, int, float, bool))
        }

        metadatas.append(metadata)

    if not ids:
        return 0

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(ids)


# --------------------------------------------------
# GET COLLECTION COUNT
# --------------------------------------------------

def get_collection_count():

    if collection is None:
        initialize_vector_store()

    return collection.count()


# --------------------------------------------------
# CLEAR VECTOR DATABASE
# --------------------------------------------------

def clear_vector_store():

    global client, collection

    if client is None:
        initialize_vector_store()

    client.delete_collection(COLLECTION_NAME)

    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    return True