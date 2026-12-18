import requests
from urllib.parse import urlparse, quote
import os
import requests
from dotenv import load_dotenv
from urllib.parse import urlparse, quote

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

HEADERS = {}

if GITHUB_TOKEN:
    HEADERS["Authorization"] = f"Bearer {GITHUB_TOKEN}"

BASE_URL = "https://api.github.com"

SUPPORTED_EXTENSIONS = (
    ".py", ".java", ".js", ".jsx", ".ts", ".tsx",
    ".html", ".css", ".cpp", ".c", ".h", ".md"
)

IGNORED_FOLDERS = {
    "node_modules", "venv", ".venv", ".git",
    "__pycache__", "dist", "build", ".idea"
}


def get_repository_files(repo_url):

    parsed_url = urlparse(repo_url)
    parts = parsed_url.path.strip("/").split("/")

    if parsed_url.netloc not in ["github.com", "www.github.com"] or len(parts) < 2:
        print("Invalid GitHub URL!")
        return []

    owner = parts[0]
    repo = parts[1].replace(".git", "")

    try:
        repo_api = f"{BASE_URL}/repos/{owner}/{repo}"
        response = requests.get(repo_api, headers=HEADERS, timeout=15)
        response.raise_for_status()

        repo_data = response.json()
        branch = repo_data["default_branch"]

        tree_api = (
            f"{BASE_URL}/repos/{owner}/{repo}/git/trees/"
            f"{quote(branch, safe='')}?recursive=1"
        )

        tree_response = requests.get(tree_api, headers=HEADERS, timeout=30)
        tree_response.raise_for_status()

        files = tree_response.json()["tree"]

        repository_files = []

        for item in files:

            if item["type"] != "blob":
                continue

            path = item["path"]
            folders = path.split("/")

            if any(folder in IGNORED_FOLDERS for folder in folders[:-1]):
                continue

            if not path.lower().endswith(SUPPORTED_EXTENSIONS):
                continue

            if item.get("size", 0) > 100000:
                continue

            raw_url = (
                f"https://raw.githubusercontent.com/"
                f"{owner}/{repo}/{quote(branch, safe='')}/{quote(path, safe='/')}"
            )

            file_response = requests.get(raw_url, timeout=15)

            if file_response.status_code == 200:

                repository_files.append({
                    "file_name": path,
                    "content": file_response.text
                })

        return repository_files

    except requests.exceptions.RequestException as error:
        print("GitHub request failed:", error)
        return []


if __name__ == "__main__":

    url = input("Enter GitHub Repository URL: ")

    files = get_repository_files(url)

    print("\nTotal files fetched:", len(files))