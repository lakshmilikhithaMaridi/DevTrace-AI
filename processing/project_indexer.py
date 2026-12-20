from pathlib import Path

from processing.code_chunker import chunk_code
from processing.document_parser import parse_document
from processing.document_chunker import chunk_document
from processing.embedding_generator import embed_chunks
from retrieval.vector_store import add_chunks, clear_vector_store


CODE_EXTENSIONS = {
    ".py", ".java", ".js", ".jsx", ".ts", ".tsx",
    ".c", ".cpp", ".h", ".hpp", ".cs",
    ".go", ".rs", ".php", ".rb", ".swift",
    ".kt", ".html", ".css", ".sql", ".sh"
}

DOCUMENT_EXTENSIONS = {
    ".pdf", ".docx", ".txt", ".md"
}


def index_project_files(project_files, clear_existing=True):
    """
    Process project files, generate embeddings and store vectors.

    Reuses previously parsed documents to avoid duplicate extraction.
    """

    if not project_files:
        return {
            "total_files": 0,
            "processed_files": 0,
            "skipped_files": 0,
            "total_chunks": 0,
            "stored_chunks": 0,
            "errors": [],
            "status": "No files available for indexing."
        }

    all_chunks = []
    processed_files = 0
    skipped_files = 0
    errors = []

    # STEP 1: Process project files

    for file_data in project_files:

        file_name = file_data.get("file_name", "unknown")

        if file_data.get("error"):
            skipped_files += 1
            errors.append(
                f"{file_name}: {file_data['error']}"
            )
            continue

        content = file_data.get("content", "")
        raw_content = file_data.get("raw_content")
        extension = Path(file_name).suffix.lower()

        try:

            # SOURCE CODE PROCESSING

            if extension in CODE_EXTENSIONS:

                if isinstance(content, bytes):
                    content = content.decode(
                        "utf-8",
                        errors="replace"
                    )

                if not content.strip():
                    skipped_files += 1
                    continue

                chunks = chunk_code(
                    file_name,
                    content
                )

            # DOCUMENT PROCESSING

            elif extension in DOCUMENT_EXTENSIONS:

                parsed_document = file_data.get(
                    "parsed_document"
                )

                # Reuse cached parsing when available.
                if parsed_document is None:

                    if raw_content is not None:
                        document_content = raw_content

                    elif isinstance(content, bytes):
                        document_content = content

                    else:
                        document_content = content.encode("utf-8")

                    parsed_document = parse_document(
                        file_name,
                        document_content
                    )

                if not isinstance(parsed_document, dict):
                    raise ValueError(
                        "Invalid parsed document."
                    )

                if "error" in parsed_document:
                    raise ValueError(
                        parsed_document["error"]
                    )

                chunks = chunk_document(
                    file_name,
                    parsed_document
                )

            else:
                skipped_files += 1
                continue

            if chunks:
                all_chunks.extend(chunks)
                processed_files += 1

            else:
                skipped_files += 1
                errors.append(
                    f"{file_name}: No extractable content or chunks generated."
                )

        except Exception as error:

            skipped_files += 1
            errors.append(
                f"{file_name}: {str(error)}"
            )

    # STEP 2: Validate generated chunks

    if not all_chunks:
        return {
            "total_files": len(project_files),
            "processed_files": processed_files,
            "skipped_files": skipped_files,
            "total_chunks": 0,
            "stored_chunks": 0,
            "errors": errors,
            "status": "No valid chunks generated."
        }

    # STEP 3: Generate embeddings

    try:

        embedded_chunks = embed_chunks(all_chunks)

    except Exception as error:

        return {
            "total_files": len(project_files),
            "processed_files": processed_files,
            "skipped_files": skipped_files,
            "total_chunks": len(all_chunks),
            "stored_chunks": 0,
            "errors": errors + [str(error)],
            "status": "Embedding generation failed."
        }

    if not embedded_chunks:

        return {
            "total_files": len(project_files),
            "processed_files": processed_files,
            "skipped_files": skipped_files,
            "total_chunks": len(all_chunks),
            "stored_chunks": 0,
            "errors": errors,
            "status": "No embeddings generated."
        }

    # STEP 4: Replace previous vectors when requested

    if clear_existing:
        clear_vector_store()

    # STEP 5: Store embeddings

    try:

        stored_chunks = add_chunks(
            embedded_chunks
        )

    except Exception as error:

        return {
            "total_files": len(project_files),
            "processed_files": processed_files,
            "skipped_files": skipped_files,
            "total_chunks": len(all_chunks),
            "stored_chunks": 0,
            "errors": errors + [str(error)],
            "status": "Failed to store embeddings."
        }

    # STEP 6: Return indexing statistics

    return {
        "total_files": len(project_files),
        "processed_files": processed_files,
        "skipped_files": skipped_files,
        "total_chunks": len(all_chunks),
        "stored_chunks": stored_chunks,
        "errors": errors,
        "status": "Project indexed successfully!"
    }