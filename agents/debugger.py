"""
Debugger Agent - Fixed for Gemini (asks for each file separately)
"""

import os
import re
from state import AppState
from dotenv import load_dotenv
load_dotenv(override=True)
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage


def debugger(state: AppState) -> AppState:
    print(f"[Debugger] Reviewing code for: {state.get('app_name', 'app')}")

    files = state.get("files", {})
    if not files:
        print("[Debugger] No files to debug.")
        return {
            **state,
            "files_fixed": {},
            "debug_report": "No files provided.",
            "current_agent": "debugger_done",
        }

    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=0.1,
        max_output_tokens=8192,
    )

    fixed_files = {}
    issues_found = []

    for filename, content in files.items():
        if filename == "README.md":
            fixed_files[filename] = content
            continue

        ext = filename.split(".")[-1]
        lang_map = {"html": "HTML", "css": "CSS", "js": "JavaScript"}
        lang = lang_map.get(ext, ext.upper())

        prompt = f"""
You are a code reviewer. Review and fix this {lang} file for an app called "{state.get('app_name', 'app')}".

=== {filename} ===
{content}

Fix any issues:
{"- All tags properly closed, CSS/JS linked correctly, no broken attributes" if ext == "html" else ""}
{"- All selectors valid, CSS variables defined in :root, responsive styles present" if ext == "css" else ""}
{"- No undefined variables, DOM selectors match HTML, DOMContentLoaded wrapper" if ext == "js" else ""}

Return ONLY the fixed raw {lang} code. No explanation, no markdown, no code fences.
If no issues found, return the original code unchanged.
"""
        try:
            r = llm.invoke([HumanMessage(content=prompt)])
            fixed = r.content.strip()
            # Strip code fences
            fixed = re.sub(r'^```\w*\s*', '', fixed)
            fixed = re.sub(r'\s*```$', '', fixed)
            fixed_files[filename] = fixed
            print(f"[Debugger] ✅ Reviewed: {filename}")
        except Exception as e:
            print(f"[Debugger] ⚠ Could not fix {filename}, keeping original: {e}")
            fixed_files[filename] = content
            issues_found.append(f"{filename}: {str(e)}")

    report = "All files reviewed and fixed." if not issues_found else f"Issues: {'; '.join(issues_found)}"
    print(f"[Debugger] Done. {report}")

    return {
        **state,
        "files_fixed": fixed_files,
        "debug_report": report,
        "current_agent": "debugger_done",
    }