import re
import requests

from ingestion.file_classifier import classify_file


GITHUB_API = "https://api.github.com"

MAX_FILES = 500
MAX_FILE_SIZE = 2 * 1024 * 1024  # 2 MB per file


def parse_github_url(repo_url: str) -> tuple:
    """
    Extract owner and repository name from a GitHub URL.
    """

    pattern = (
        r"(?:https?://)?github\.com/"
        r"([^/\s]+)/([^/\s#?]+)"
    )

    match = re.match(pattern, repo_url.strip())

    if not match:
        raise ValueError("Invalid GitHub repository URL.")

    owner = match.group(1)
    repo = match.group(2).removesuffix(".git")

    return owner, repo


def load_github_repository(repo_url: str) -> dict:
    """
    Load supported files from a public GitHub repository.
    """

    owner, repo = parse_github_url(repo_url)

    headers = {
        "Accept": "application/vnd.github+json"
    }

    api_url = (
        f"{GITHUB_API}/repos/{owner}/{repo}/git/trees/HEAD"
    )

    response = requests.get(
        api_url,
        headers=headers,
        params={"recursive": "1"},
        timeout=30
    )

    if response.status_code == 404:
        raise ValueError(
            "Repository not found or repository is private."
        )

    response.raise_for_status()

    tree_data = response.json()

    if tree_data.get("truncated"):
        raise ValueError(
            "Repository is too large for this initial loader."
        )

    loaded_files = []

    for item in tree_data.get("tree", []):

        if item.get("type") != "blob":
            continue

        if len(loaded_files) >= MAX_FILES:
            break

        file_path = item["path"]

        file_info = classify_file(file_path)

        if not file_info["supported"]:
            continue

        if item.get("size", 0) > MAX_FILE_SIZE:
            continue

        file_url = item.get("url")

        if not file_url:
            continue

        try:
            file_response = requests.get(
                file_url,
                headers=headers,
                timeout=20
            )

            file_response.raise_for_status()

            file_data = file_response.json()

            import base64

            content = base64.b64decode(
                file_data["content"]
            ).decode("utf-8", errors="replace")

            loaded_files.append({
                "file_name": file_path,
                "extension": file_info["extension"],
                "category": file_info["category"],
                "language": file_info["language"],
                "content": content,
                "character_count": len(content)
            })

        except Exception:
            continue

    return {
        "repository": f"{owner}/{repo}",
        "total_files": len(loaded_files),
        "files": loaded_files
    }