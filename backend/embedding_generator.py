import json
from sentence_transformers import SentenceTransformer


# Load the embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


def generate_embeddings():

    # Load code chunks
    with open("backend/data/code_chunks.json", "r", encoding="utf-8") as file:
        chunks = json.load(file)

    print("Total chunks loaded:", len(chunks))

    # Extract code content
    code_texts = [chunk["content"] for chunk in chunks]

    # Generate embeddings
    embeddings = model.encode(code_texts)

    print("\nEmbeddings generated successfully!")
    print("Total embeddings:", len(embeddings))
    print("Embedding dimensions:", len(embeddings[0]))

    return embeddings


if __name__ == "__main__":
    generate_embeddings()
    