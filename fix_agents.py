import os

# Read the key
from dotenv import load_dotenv
load_dotenv(override=True)
api_key = os.getenv("GOOGLE_API_KEY")

files = [
    "agents/orchestrator.py",
    "agents/designer.py", 
    "agents/developer.py",
    "agents/debugger.py",
]

for filepath in files:
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # Replace import
    content = content.replace(
        "from langchain_openai import ChatOpenAI",
        "import os\nfrom dotenv import load_dotenv\nload_dotenv(override=True)\nfrom langchain_google_genai import ChatGoogleGenerativeAI"
    )

    # Replace model instantiation lines
    content = content.replace(
        'ChatOpenAI(\n        model="gpt-4o",\n        temperature=0.7,\n    )',
        f'ChatGoogleGenerativeAI(\n        model="gemini-2.5-flash",\n        google_api_key=os.getenv("GOOGLE_API_KEY"),\n        temperature=0.7,\n    )'
    )
    content = content.replace(
        'ChatOpenAI(model="gpt-4o", temperature=0.8)',
        f'ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=os.getenv("GOOGLE_API_KEY"), temperature=0.8)'
    )
    content = content.replace(
        'ChatOpenAI(\n        model="gpt-4o",\n        temperature=0.3,\n        max_tokens=4096,\n    )',
        f'ChatGoogleGenerativeAI(\n        model="gemini-2.5-flash",\n        google_api_key=os.getenv("GOOGLE_API_KEY"),\n        temperature=0.3,\n        max_output_tokens=4096,\n    )'
    )
    content = content.replace(
        'ChatOpenAI(\n        model="gpt-4o",\n        temperature=0.1,\n        max_tokens=4096,\n    )',
        f'ChatGoogleGenerativeAI(\n        model="gemini-2.5-flash",\n        google_api_key=os.getenv("GOOGLE_API_KEY"),\n        temperature=0.1,\n        max_output_tokens=4096,\n    )'
    )

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"✅ Fixed: {filepath}")

print("\nAll agents updated! Now run: python pipeline.py")