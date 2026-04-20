from typing import TypedDict, Annotated, Optional
import operator


def keep_last(a, b):
    return b


class AppState(TypedDict):
    prompt: Annotated[str, keep_last]
    session_id: Annotated[str, keep_last]
    design_spec: Annotated[str, keep_last]
    dev_spec: Annotated[str, keep_last]
    app_name: Annotated[str, keep_last]
    ui_plan: Annotated[str, keep_last]
    color_scheme: Annotated[dict, keep_last]
    component_list: Annotated[list, keep_last]
    files: Annotated[dict, keep_last]
    tech_stack: Annotated[str, keep_last]
    debug_report: Annotated[str, keep_last]
    files_fixed: Annotated[dict, keep_last]
    repo_url: Annotated[str, keep_last]
    live_url: Annotated[str, keep_last]
    deploy_status: Annotated[str, keep_last]
    errors: Annotated[list, operator.add]
    current_agent: Annotated[str, keep_last]
    generation_time_ms: Annotated[Optional[int], keep_last]