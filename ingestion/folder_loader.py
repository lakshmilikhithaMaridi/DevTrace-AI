from pathlib import Path

from ingestion.file_classifier import classify_file
from ingestion.file_loader import load_file


IGNORED_DIRECTORIES = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    ".pytest_cache",
    "dist",
    "build",
    ".idea",
    ".vscode",
}


def load_folder(folder_path: str) -> list:
    """
    Scan a folder and load all supported files.
    """

    root_path = Path(folder_path)

    if not root_path.exists():
        raise FileNotFoundError("The specified folder does not exist.")

    if not root_path.is_dir():
        raise NotADirectoryError("The specified path is not a folder.")

    loaded_files = []

    for file_path in root_path.rglob("*"):

        if not file_path.is_file():
            continue

        relative_path = file_path.relative_to(root_path)

        if any(
            part in IGNORED_DIRECTORIES
            for part in relative_path.parts
        ):
            continue

        file_info = classify_file(file_path.name)

        if not file_info["supported"]:
            continue

        try:
            file_content = file_path.read_bytes()

            uploaded_file = type(
                "UploadedFile",
                (),
                {
                    "name": str(relative_path),
                    "getvalue": lambda self, content=file_content: content
                }
            )()

            file_data = load_file(uploaded_file)

            file_data["relative_path"] = str(relative_path)
            file_data["category"] = file_info["category"]
            file_data["language"] = file_info["language"]

            loaded_files.append(file_data)

        except Exception as error:
            loaded_files.append({
                "file_name": str(relative_path),
                "error": str(error)
            })

    return loaded_files
