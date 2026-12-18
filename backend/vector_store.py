import chromadb
from sentence_transformers import SentenceTransformer
import json


# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Create persistent ChromaDB storage
client = chromadb.PersistentClient(path="backend/chroma_db")

# Create or access collection
collection = client.get_or_create_collection(
    name="codebase"
)


def store_embeddings():

    # Load code chunks
    with open("backend/data/code_chunks.json", "r", encoding="utf-8") as file:
        chunks = json.load(file)

    if not chunks:
        print("No code chunks found!")
        return

    documents = [chunk["content"] for chunk in chunks]

    ids = [
        f"{chunk['file_name']}_{chunk['chunk_id']}"
        for chunk in chunks
    ]

    metadatas = [
        {
            "file_name": chunk["file_name"],
            "chunk_id": chunk["chunk_id"],
            "language": chunk["language"]
        }
        for chunk in chunks
    ]

    # Generate embeddings
    embeddings = model.encode(documents).tolist()

    # Store in ChromaDB
    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print("\nEmbeddings stored successfully!")
    print("Total stored:", collection.count())


if __name__ == "__main__":
    store_embeddings()