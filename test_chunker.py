from processing.code_chunker import chunk_code


sample_code = """
def large_function():

    print("Starting")

    print("Processing data 1")
    print("Processing data 2")
    print("Processing data 3")
    print("Processing data 4")
    print("Processing data 5")
    print("Processing data 6")
    print("Processing data 7")
    print("Processing data 8")
    print("Processing data 9")
    print("Processing data 10")

    print("Completed")
"""


def test_code_chunking():

    chunks = chunk_code(
        "sample.py",
        sample_code,
        chunk_size=80,
        overlap=60
    )

    assert chunks is not None
    assert len(chunks) > 0


def test_chunk_structure():

    chunks = chunk_code(
        "sample.py",
        sample_code,
        chunk_size=80,
        overlap=60
    )

    for chunk in chunks:

        assert "chunk_id" in chunk
        assert "file_name" in chunk
        assert "start_line" in chunk
        assert "end_line" in chunk
        assert "content" in chunk


def test_chunk_file_name():

    chunks = chunk_code(
        "sample.py",
        sample_code,
        chunk_size=80,
        overlap=60
    )

    for chunk in chunks:

        assert chunk["file_name"] == "sample.py"


def test_chunk_content():

    chunks = chunk_code(
        "sample.py",
        sample_code,
        chunk_size=80,
        overlap=60
    )

    combined_content = "\n".join(
        chunk["content"] for chunk in chunks
    )

    assert "large_function" in combined_content
    assert "Starting" in combined_content
    assert "Completed" in combined_content