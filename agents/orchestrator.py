"""
Orchestrator Agent
------------------
- Receives the raw user prompt
- Breaks it into a design spec (for Designer) and a dev spec (for Developer)
- Determines tech stack, app name, and component list
- Acts as the brain of the pipeline
"""

import json
import re
from state import AppState
import os
from dotenv import load_dotenv
load_dotenv(override=True)
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage


ORCHESTRATOR_SYSTEM_PROMPT = """
You are the Orchestrator agent of a multi-agent web app builder called AutoMETHic-Web.

Your job is to take a user's natural language prompt and produce a structured JSON plan 
that will guide a Designer agent and a Developer agent working in parallel.

Return ONLY valid JSON — no markdown, no explanation, no code fences.

JSON schema:
{
  "app_name": "short-kebab-case-name",
  "design_spec": "Detailed UI/UX description: layout, components, colors, interactions",
  "dev_spec": "Detailed technical spec: what files to generate, logic, API routes if needed",
  "tech_stack": "HTML/CSS/Vanilla JS",
  "component_list": ["Navbar", "HeroSection", "FeatureCards", "Footer"],
  "color_scheme": {
    "primary": "#hex",
    "secondary": "#hex",
    "background": "#hex",
    "text": "#hex",
    "accent": "#hex"
  }
}

Rules:
- Keep tech_stack as "HTML/CSS/Vanilla JS" unless the user explicitly asks for React
- app_name must be URL-safe (kebab-case, no spaces)
- design_spec should be thorough enough for a designer to build a complete UI
- dev_spec should be thorough enough for a developer to write all the code
- color_scheme must use real hex values that look great together
- component_list must match the actual sections of the app
"""


def orchestrator(state: AppState) -> AppState:
    """
    Orchestrator agent: plans the full app from a natural language prompt.
    """
    print(f"[Orchestrator] Planning app from prompt: {state['prompt'][:80]}...")

    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=0.7,
    )

    messages = [
        SystemMessage(content=ORCHESTRATOR_SYSTEM_PROMPT),
        HumanMessage(content=f"User prompt: {state['prompt']}"),
    ]

    try:
        response = llm.invoke(messages)
        raw = response.content.strip()

        # Strip markdown code fences if present
        raw = re.sub(r"^```json\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)

        plan = json.loads(raw)

        print(f"[Orchestrator] App name: {plan['app_name']}")
        print(f"[Orchestrator] Tech stack: {plan['tech_stack']}")
        print(f"[Orchestrator] Components: {plan['component_list']}")

        return {
            **state,
            "app_name": plan["app_name"],
            "design_spec": plan["design_spec"],
            "dev_spec": plan["dev_spec"],
            "tech_stack": plan["tech_stack"],
            "component_list": plan.get("component_list", []),
            "color_scheme": plan.get("color_scheme", {}),
            "current_agent": "orchestrator_done",
            "errors": [],
        }

    except json.JSONDecodeError as e:
        print(f"[Orchestrator] JSON parse error: {e}")
        return {
            **state,
            "errors": [f"Orchestrator JSON parse error: {str(e)}"],
            "current_agent": "orchestrator_error",
        }
    except Exception as e:
        print(f"[Orchestrator] Error: {e}")
        return {
            **state,
            "errors": [f"Orchestrator error: {str(e)}"],
            "current_agent": "orchestrator_error",
        }