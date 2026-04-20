"""
AutoMETHic-Web — Main LangGraph Pipeline
-----------------------------------------
Wires the 5-agent pipeline:
  Orchestrator → (Designer ∥ Developer) → Debugger → Deployer

LangGraph handles parallel execution of Designer + Developer automatically
when both are connected as successors of Orchestrator.
"""

import sys
import os
import time
from uuid import uuid4
from dotenv import load_dotenv

load_dotenv()

# Add agents directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "agents"))

from langgraph.graph import StateGraph, END
from state import AppState
from agents.orchestrator import orchestrator
from agents.designer import designer
from agents.developer import developer
from agents.debugger import debugger
from agents.deployer import deployer


def merge_designer_developer(state: AppState) -> AppState:
    """
    Merge node: waits for both Designer and Developer to finish, then passes
    the combined state into the Debugger. LangGraph calls this automatically
    once both parallel branches complete.
    """
    print("[Merge] Designer + Developer both done. Passing to Debugger...")
    return {**state, "current_agent": "merge_done"}


def build_graph() -> StateGraph:
    """
    Constructs and compiles the LangGraph state machine.
    """
    graph = StateGraph(AppState)

    # Register all nodes
    graph.add_node("orchestrator", orchestrator)
    graph.add_node("designer", designer)
    graph.add_node("developer", developer)
    graph.add_node("merge", merge_designer_developer)
    graph.add_node("debugger", debugger)
    graph.add_node("deployer", deployer)

    # Entry point
    graph.set_entry_point("orchestrator")

    # Orchestrator fans out to Designer AND Developer in parallel
    graph.add_edge("orchestrator", "designer")
    graph.add_edge("orchestrator", "developer")

    # Both parallel branches merge before Debugger
    graph.add_edge("designer", "merge")
    graph.add_edge("developer", "merge")

    # Sequential: merge → debugger → deployer → end
    graph.add_edge("merge", "debugger")
    graph.add_edge("debugger", "deployer")
    graph.add_edge("deployer", END)

    return graph.compile()


def run_pipeline(prompt: str) -> dict:
    """
    Main entry point: runs the full 5-agent pipeline for a given prompt.

    Args:
        prompt: Natural language description of the web app to build.

    Returns:
        Final state dict with repo_url, live_url, files, debug_report, etc.
    """
    print("\n" + "="*60)
    print("AutoMETHic-Web Pipeline Starting")
    print("="*60)
    print(f"Prompt: {prompt}")
    print("="*60 + "\n")

    start_time = time.time()

    initial_state: AppState = {
        "prompt": prompt,
        "session_id": uuid4().hex,
        "design_spec": "",
        "dev_spec": "",
        "app_name": "",
        "ui_plan": "",
        "color_scheme": {},
        "component_list": [],
        "files": {},
        "tech_stack": "HTML/CSS/Vanilla JS",
        "debug_report": "",
        "files_fixed": {},
        "repo_url": "",
        "live_url": "",
        "deploy_status": "pending",
        "errors": [],
        "current_agent": "start",
        "generation_time_ms": None,
    }

    graph = build_graph()
    final_state = graph.invoke(initial_state)

    elapsed_ms = int((time.time() - start_time) * 1000)
    final_state["generation_time_ms"] = elapsed_ms

    print("\n" + "="*60)
    print("Pipeline Complete")
    print("="*60)
    print(f"App name:     {final_state.get('app_name')}")
    print(f"Repo URL:     {final_state.get('repo_url')}")
    print(f"Live URL:     {final_state.get('live_url')}")
    print(f"Deploy:       {final_state.get('deploy_status')}")
    print(f"Files:        {list(final_state.get('files_fixed', {}).keys())}")
    print(f"Errors:       {final_state.get('errors', [])}")
    print(f"Time:         {elapsed_ms}ms")
    print("="*60 + "\n")

    return final_state


if __name__ == "__main__":
    # Quick test
    prompt = sys.argv[1] if len(sys.argv) > 1 else (
        "Build a SaaS landing page for a productivity app called FocusFlow. "
        "It has a hero section, features grid, pricing table with 3 tiers, and a footer."
    )
    result = run_pipeline(prompt)