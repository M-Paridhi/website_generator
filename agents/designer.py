"""
Designer Agent
--------------
- Receives design_spec and color_scheme from Orchestrator
- Produces a detailed UI plan: component structure, CSS variables, layout grid
- Outputs ui_plan used by the Developer agent when generating CSS/HTML
"""

import json
import re
from state import AppState
import os
from dotenv import load_dotenv
load_dotenv(override=True)
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage


DESIGNER_SYSTEM_PROMPT = """
You are the Designer agent of AutoMETHic-Web — an expert UI/UX designer and design systems engineer.

You receive a design spec and color scheme, and your job is to produce a detailed UI plan 
that a Developer agent will use to write real HTML/CSS code.

Return ONLY valid JSON — no markdown, no explanation, no code fences.

JSON schema:
{
  "css_variables": {
    "--color-primary": "#hex",
    "--color-secondary": "#hex",
    "--color-bg": "#hex",
    "--color-text": "#hex",
    "--color-accent": "#hex",
    "--font-heading": "font-family string",
    "--font-body": "font-family string",
    "--border-radius": "8px",
    "--shadow": "box-shadow value"
  },
  "layout": "description of page layout: grid, flex, sections",
  "typography": {
    "heading_scale": "e.g. 3rem / 2rem / 1.5rem / 1.25rem",
    "body_size": "1rem",
    "line_height": "1.6"
  },
  "components": [
    {
      "name": "ComponentName",
      "html_structure": "Brief description of the HTML elements to use",
      "css_notes": "Key styling instructions",
      "interactions": "Hover effects, animations, JS behavior"
    }
  ],
  "animations": "Global animation style: subtle fades, slide-ins, none, etc.",
  "responsive_notes": "How layout changes on mobile",
  "google_fonts": "Two Google Fonts import URL to use (or empty string)"
}

Rules:
- css_variables must use real, harmonious hex values
- Components must map to the component_list provided
- Make it look like a premium, modern SaaS product
- google_fonts should return a valid Google Fonts @import URL or empty string
- interactions should be JS-achievable (scroll animations, hover states, modals)
"""


def designer(state: AppState) -> AppState:
    """
    Designer agent: produces detailed UI plan from design spec + color scheme.
    """
    print(f"[Designer] Creating UI plan for: {state.get('app_name', 'app')}")

    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=os.getenv("GOOGLE_API_KEY"), temperature=0.8)

    user_message = f"""
Design spec: {state.get('design_spec', '')}

Color scheme: {json.dumps(state.get('color_scheme', {}), indent=2)}

Component list: {json.dumps(state.get('component_list', []), indent=2)}

App name: {state.get('app_name', 'my-app')}
"""

    messages = [
        SystemMessage(content=DESIGNER_SYSTEM_PROMPT),
        HumanMessage(content=user_message),
    ]

    try:
        response = llm.invoke(messages)
        raw = response.content.strip()
        raw = re.sub(r"^```json\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)

        ui_plan_data = json.loads(raw)

        print(f"[Designer] UI plan ready. Components: {len(ui_plan_data.get('components', []))}")

        return {
            **state,
            "ui_plan": json.dumps(ui_plan_data, indent=2),
            "current_agent": "designer_done",
        }

    except json.JSONDecodeError as e:
        print(f"[Designer] JSON parse error: {e}")
        return {
            **state,
            "ui_plan": "{}",
            "errors": [f"Designer JSON parse error: {str(e)}"],
            "current_agent": "designer_error",
        }
    except Exception as e:
        print(f"[Designer] Error: {e}")
        return {
            **state,
            "ui_plan": "{}",
            "errors": [f"Designer error: {str(e)}"],
            "current_agent": "designer_error",
        }