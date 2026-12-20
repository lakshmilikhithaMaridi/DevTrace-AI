from pathlib import Path
from zipfile import ZipFile, BadZipFile
from io import BytesIO
import tempfile

from ingestion.folder_loader import load_folder


MAX_EXTRACTED_SIZE = 200 * 1024 * 1024  # 200 MB


def load_zip_file(uploaded_file) -> dict:
    """
    Safely extract a ZIP file and load its supported files.
    """

    file_name = uploaded_file.name

    if not file_name.lower().endswith(".zip"):
        raise ValueError("Only ZIP files are supported.")

    zip_content = uploaded_file.getvalue()

    try:
        with tempfile.TemporaryDirectory() as temp_directory:

            extraction_path = Path(temp_directory).resolve()

            with ZipFile(BytesIO(zip_content)) as zip_ref:

                total_size = sum(
                    item.file_size
                    for item in zip_ref.infolist()
                )

                if total_size > MAX_EXTRACTED_SIZE:
                    raise ValueError(
                        "ZIP file exceeds the 200 MB extraction limit."
                    )

                for item in zip_ref.infolist():

                    target_path = (
                        extraction_path / item.filename
                    ).resolve()

                    if not target_path.is_relative_to(extraction_path):
                        raise ValueError(
                            "Unsafe ZIP file path detected."
                        )

                zip_ref.extractall(extraction_path)

            loaded_files = load_folder(
                str(extraction_path)
            )

            return {
                "zip_file_name": file_name,
                "total_files": len(loaded_files),
                "files": loaded_files
            }

    except BadZipFile:
        raise ValueError("The uploaded file is not a valid ZIP archive.")
    