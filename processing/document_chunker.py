import hashlib


def split_text(text: str, chunk_size: int, overlap: int) -> list:
    """Split text into smaller chunks with overlap."""

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    words = text.split()

    chunks = []
    start = 0

    while start < len(words):

        end = start + chunk_size

        chunk_text = " ".join(words[start:end])

        if chunk_text.strip():
            chunks.append(chunk_text)

        if end >= len(words):
            break

        start = end - overlap

    return chunks


def generate_chunk_id(file_name: str, index: int, content: str) -> str:
    """Generate a unique ID for each chunk."""

    raw_text = f"{file_name}_{index}_{content}"

    return hashlib.md5(
        raw_text.encode("utf-8")
    ).hexdigest()


def chunk_document(
    file_name: str,
    parsed_document: dict,
    chunk_size: int = 200,
    overlap: int = 40
) -> list:
    """
    Split parsed document sections into smaller chunks.
    Preserve headings, page numbers and section information.
    """

    if "error" in parsed_document:
        return []

    document_type = parsed_document.get(
        "document_type", "UNKNOWN"
    )

    sections = parsed_document.get("sections", [])

    all_chunks = []
    chunk_index = 1

    for section_index, section in enumerate(sections, start=1):

        content = section.get("content", "").strip()
        heading = section.get("heading", "").strip()

        if not content:
            continue

        # Include heading in the chunk content.
        if heading:
            content = f"{heading}\n{content}"

        text_chunks = split_text(
            content,
            chunk_size,
            overlap
        )

        for text in text_chunks:

            chunk_id = generate_chunk_id(
                file_name,
                chunk_index,
                text
            )

            chunk_data = {
                "chunk_id": chunk_id,
                "file_name": file_name,
                "document_type": document_type,
                "chunk_index": chunk_index,
                "section_index": section_index,
                "content": text
            }

            if heading:
                chunk_data["heading"] = heading

            if "page" in section:
                chunk_data["page"] = section["page"]

            if "type" in section:
                chunk_data["section_type"] = section["type"]

            if "style" in section:
                chunk_data["style"] = section["style"]

            all_chunks.append(chunk_data)

            chunk_index += 1

    return all_chunks