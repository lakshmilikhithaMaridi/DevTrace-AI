from pathlib import Path

from ingestion.file_classifier import classify_file


SPECIAL_FILES = {
    "dockerfile": "Dockerfile",
    "makefile": "Makefile",
    "jenkinsfile": "Groovy",
    "rakefile": "Ruby",
}


def detect_language(file_name: str, content: str = "") -> str:
    """
    Detect the programming language of a file.
    """

    file_name_lower = Path(file_name).name.lower()

    # Check special filenames
    if file_name_lower in SPECIAL_FILES:
        return SPECIAL_FILES[file_name_lower]

    # Check file extension
    file_info = classify_file(file_name)

    language = file_info.get("language")

    if language:
        return language

    # Detect language using shebang
    first_line = content.splitlines()[0] if content else ""

    if first_line.startswith("#!"):
        if "python" in first_line.lower():
            return "Python"

        if "bash" in first_line.lower():
            return "Shell"

        if "ruby" in first_line.lower():
            return "Ruby"

        if "node" in first_line.lower():
            return "JavaScript"

    return "Unknown"


def detect_languages(files: list) -> list:
    """
    Detect languages for multiple files.
    """

    results = []

    for file_data in files:

        file_name = file_data.get("file_name", "")
        content = file_data.get("content", "")

        language = detect_language(file_name, content)

        results.append({
            "file_name": file_name,
            "language": language
        })

    return results


def get_language_statistics(files: list) -> dict:
    """
    Count the number of files belonging to each language.
    """

    statistics = {}

    detected_files = detect_languages(files)

    for file_data in detected_files:

        language = file_data["language"]

        statistics[language] = (
            statistics.get(language, 0) + 1
        )

    return statistics