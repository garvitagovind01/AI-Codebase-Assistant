import os
from dotenv import load_dotenv
from google import genai

# Load API key from backend/.env
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("Gemini API key not found!")
else:
    client = genai.Client(api_key=API_KEY)

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Explain Python in 3 simple sentences."
    )

    print("\nGemini Response:\n")
    print(response.text)