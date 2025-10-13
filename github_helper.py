"""
# @ Author: Meet Patel
# @ Create Time: 2025-10-06 19:05:10
# @ Modified by: Meet Patel
# @ Modified time: 2025-10-12 23:13:14
# @ Description:
"""

import requests
import base64
import os
from pathlib import Path
from typing import Optional
from config import _log, CACHE_DIR


def upload_to_github(
    token: str,
    repo_owner: str,
    repo_name: str,
    local_file_path: Path,
    path_in_repo: str,
    commit_message: str,
    branch: str = "main",
) -> Optional[requests.Response]:
    """
    Uploads or updates a file in a GitHub repository.

    Args:
        token: Your GitHub personal access token.
        repo_owner: The owner of the repository.
        repo_name: The name of the repository.
        local_file_path: The local path to the file to upload.
        path_in_repo: The desired path for the file within the repository.
        commit_message: The commit message.
        branch: The branch to commit to. Defaults to "main".

    Returns:
        The `requests.Response` object if successful, otherwise None.
    """
    # API endpoint
    url = (
        f"https://api.github.com/repos/{repo_owner}/{repo_name}/contents/{path_in_repo}"
    )

    # Headers for authentication
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
    }

    # Read and encode the file
    try:
        with open(local_file_path, "rb") as file:
            file_content = file.read()
        encoded_content = base64.b64encode(file_content).decode("utf-8")
    except FileNotFoundError:
        _log.error(f"Error: Local file not found at '{local_file_path}'")
        return None

    # Data for the API request
    data = {"message": commit_message, "content": encoded_content, "branch": branch}

    # Make the request to create or update the file
    response = requests.put(url, headers=headers, json=data)
    return response


def upload_directory_to_github(
    token: str,
    repo_owner: str,
    repo_name: str,
    branch: str,
    local_directory_path: Path,
    commit_message: str,
) -> None:
    """
    Uploads all files from a local directory to a specified path in a GitHub repository.

    Args:
        token: Your GitHub personal access token.
        repo_owner: The owner of the repository.
        repo_name: The name of the repository.
        branch: The branch to commit to.
        local_directory_path: The local path to the directory to upload.
        commit_message: The commit message for all file uploads.
    """
    paper_files = list(local_directory_path.rglob("*"))

    for paper_file in paper_files:
        if paper_file.is_file():
            # Create the path in the repo relative to the cache directory
            # Use as_posix() to ensure forward slashes for the URL-based API path
            path_in_repo = paper_file.relative_to(CACHE_DIR).as_posix()
            _log.info(f"Uploading {path_in_repo} to GitHub...")
            upload_to_github(
                token,
                repo_owner,
                repo_name,
                paper_file,
                path_in_repo,
                commit_message,
                branch,
            )


if __name__ == "__main__":
    from dotenv import load_dotenv

    load_dotenv()
    from config import GIT_TOKEN, GIT_REPO_OWNER, GIT_REPO_NAME, GIT_BRANCH

    # --- Configuration ---
    # Example file paths and commit message for demonstration
    LOCAL_FILE_PATH = CACHE_DIR / "2112.07806v2-with-image-refs_gemini_summary.md"
    FILE_PATH_IN_REPO = "2112.07806v2-with-image-refs_gemini_summary.md"
    COMMIT_MESSAGE = "Adding file via API"
    # ---------------------

    if not GIT_TOKEN:
        print("Error: GIT_TOKEN environment variable not set.")
    else:
        # The function now uses constants imported from config.py
        response = upload_to_github(
            token=GIT_TOKEN,
            repo_owner=GIT_REPO_OWNER,
            repo_name=GIT_REPO_NAME,
            local_file_path=LOCAL_FILE_PATH,
            path_in_repo=FILE_PATH_IN_REPO,
            commit_message=COMMIT_MESSAGE,
            branch=GIT_BRANCH,
        )

        if response and response.status_code in [200, 201]:
            print("✅ File created/updated successfully!")
            # print(response.json())
        elif response:
            print(f"❌ Error: {response.status_code}, {response.text}")
