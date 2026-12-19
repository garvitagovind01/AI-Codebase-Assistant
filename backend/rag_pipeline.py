import os
from dotenv import load_dotenv
from google import genai

from vector_store import collection, model


# Load environment variables
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

API_KEY = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=API_KEY)


def retrieve_code(query, n_results=5):

    # Convert question into embedding
    query_embedding = model.encode([query]).tolist()

    total_chunks = collection.count()

    if total_chunks == 0:
        print("No code found in the database!")
        return []

    # Search similar code in ChromaDB
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(n_results, total_chunks),
        include=["documents", "metadatas"]
    )

    retrieved_code = []

    for i, document in enumerate(results["documents"][0]):

        metadata = results["metadatas"][0][i]

        retrieved_code.append({
            "file_name": metadata["file_name"],
            "language": metadata["language"],
            "code": document
        })

    return retrieved_code


def generate_answer(question):

    # Retrieve relevant code
    code_results = retrieve_code(question)

    if not code_results:
        return "No relevant code found in the repository."

    # Prepare context
    context = ""

    for item in code_results:

        context += f"""
File: {item['file_name']}
Language: {item['language']}

Code:
{item['code']}

-------------------------
"""

    # Prepare prompt
    prompt = f"""
You are an AI Codebase Assistant.

Answer the developer's question using the provided repository code.

Rules:
1. Base your answer on the provided code.
2. Do not invent functions or features.
3. If the answer cannot be found in the provided code, say so.
4. Mention the relevant file names.
5. Explain in simple language.

Repository Code:
{context}

Developer Question:
{question}
"""

    # Generate answer using Gemini
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    # Collect source file names
    sources = sorted(set(
        item["file_name"] for item in code_results
    ))
    
    # Add source references to the answer
    source_text = "\n".join(
        f"- {file_name}" for file_name in sources
    )

    return f"""
    {response.text}

    Sources used:
    {source_text}
    """


if __name__ == "__main__":

    question = input("\nAsk something about your repository: ")

    answer = generate_answer(question)

    print("\nAI Codebase Assistant:\n")
    print(answer)