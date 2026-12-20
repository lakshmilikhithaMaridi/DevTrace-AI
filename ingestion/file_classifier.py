from pathlib import Path


SOURCE_CODE_EXTENSIONS = {
    ".py": "Python",
    ".java": "Java",
    ".js": "JavaScript",
    ".mjs": "JavaScript",
    ".cjs": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".c": "C",
    ".h": "C/C++ Header",
    ".cpp": "C++",
    ".hpp": "C++",
    ".cs": "C#",
    ".php": "PHP",
    ".go": "Go",
    ".rb": "Ruby",
    ".rs": "Rust",
    ".kt": "Kotlin",
    ".swift": "Swift",
    ".dart": "Dart",
    ".r": "R",
    ".scala": "Scala",
    ".sh": "Shell",
    ".bash": "Shell",
}

DOCUMENT_EXTENSIONS = {
    ".txt": "Text Document",
    ".md": "Markdown",
    ".pdf": "PDF Document",
    ".docx": "Word Document",
}

CONFIG_EXTENSIONS = {
    ".json": "JSON",
    ".yaml": "YAML",
    ".yml": "YAML",
    ".xml": "XML",
    ".toml": "TOML",
    ".ini": "INI",
    ".properties": "Properties",
    ".env": "Environment Configuration",
}

WEB_EXTENSIONS = {
    ".html": "HTML",
    ".htm": "HTML",
    ".css": "CSS",
    ".jsx": "React JSX",
    ".vue": "Vue",
    ".svelte": "Svelte",
}

DATABASE_EXTENSIONS = {
    ".sql": "SQL",
}


def classify_file(file_name: str) -> dict:
    """
    Identify and classify an uploaded file.
    """

    path = Path(file_name)

    extension = path.suffix.lower()

    if path.name.lower() == ".env":
        extension = ".env"

    if extension in SOURCE_CODE_EXTENSIONS:
        category = "Source Code"
        language = SOURCE_CODE_EXTENSIONS[extension]
        analysis_type = "Code Analysis"

    elif extension in DOCUMENT_EXTENSIONS:
        category = "Documentation"
        language = None
        analysis_type = "Text Extraction"

    elif extension in CONFIG_EXTENSIONS:
        category = "Configuration"
        language = None
        analysis_type = "Configuration Analysis"

    elif extension in WEB_EXTENSIONS:
        category = "Web File"
        language = WEB_EXTENSIONS[extension]
        analysis_type = "Code Analysis"

    elif extension in DATABASE_EXTENSIONS:
        category = "Database File"
        language = "SQL"
        analysis_type = "Code Analysis"

    else:
        category = "Unsupported"
        language = None
        analysis_type = "Not Supported"

    return {
        "file_name": path.name,
        "extension": extension,
        "category": category,
        "language": language,
        "analysis_type": analysis_type,
        "supported": category != "Unsupported"
    }


def get_supported_extensions() -> list:
    """
    Return all supported file extensions.
    """

    extensions = (
        list(SOURCE_CODE_EXTENSIONS.keys())
        + list(DOCUMENT_EXTENSIONS.keys())
        + list(CONFIG_EXTENSIONS.keys())
        + list(WEB_EXTENSIONS.keys())
        + list(DATABASE_EXTENSIONS.keys())
    )

    return sorted(set(extensions))
