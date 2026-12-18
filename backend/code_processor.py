import os
import json
from github_test import get_repository_files


def detect_language(file_name):

    extension = os.path.splitext(file_name)[1].lower()

    languages = {
        ".py": "python",
        ".java": "java",
        ".js": "javascript",
        ".jsx": "javascript",
        ".ts": "typescript",
        ".tsx": "typescript",
        ".cpp": "cpp",
        ".c": "c",
        ".html": "html",
        ".css": "css",
        ".md": "markdown"
    }

    return languages.get(extension, "unknown")


def create_chunks(content, file_name, chunk_size=1000, overlap=200):

    chunks = []
    lines = content.splitlines(keepends=True)

    current_chunk = ""
    chunk_id = 1

    language = detect_language(file_name)

    for line in lines:

        if len(current_chunk) + len(line) > chunk_size and current_chunk:

            chunks.append({
                "file_name": file_name,
                "chunk_id": chunk_id,
                "language": language,
                "content": current_chunk
            })

            chunk_id += 1
            current_chunk = current_chunk[-overlap:]

        current_chunk += line

    if current_chunk.strip():

        chunks.append({
            "file_name": file_name,
            "chunk_id": chunk_id,
            "language": language,
            "content": current_chunk
        })

    return chunks

def save_chunks(chunks):

    os.makedirs("backend/data", exist_ok=True)

    file_path = "backend/data/code_chunks.json"

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(chunks, file, indent=4, ensure_ascii=False)

    print("\nChunks saved successfully!")
    print("Saved location:", file_path)

if __name__ == "__main__":

    repo_url = input("Enter GitHub Repository URL: ")

    files = get_repository_files(repo_url)

    all_chunks = []

    for file in files:

        chunks = create_chunks(
            file["content"],
            file["file_name"]
        )

        all_chunks.extend(chunks)
    save_chunks(all_chunks)
    print("\n--- Processing Results ---")

    print("Total files processed:", len(files))
    print("Total chunks created:", len(all_chunks))

    for chunk in all_chunks[:5]:

        print("\n----------------------")
        print("File:", chunk["file_name"])
        print("Chunk ID:", chunk["chunk_id"])
        print("Language:", chunk["language"])
        print("Preview:", chunk["content"][:150])