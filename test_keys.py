import os

# Force clear any cached value
if "GOOGLE_API_KEY" in os.environ:
    del os.environ["GOOGLE_API_KEY"]

# Load fresh from .env
from dotenv import load_dotenv
load_dotenv(override=True)

key = os.getenv("GOOGLE_API_KEY")
print("Key starts with:", key[:15] if key else "NONE")
print("Full key length:", len(key) if key else 0)

# Now test
from langchain_google_genai import ChatGoogleGenerativeAI
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=key)
response = llm.invoke("Say hello in one sentence.")
print("✅ Gemini:", response.content)