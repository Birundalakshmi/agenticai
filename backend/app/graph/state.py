from typing import Annotated, Any, TypedDict

from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    project_id: str
    user_request: str
    requirement_doc: dict[str, Any]
    ui_design: dict[str, Any]
    source_files: dict[str, str]
    test_report: dict[str, Any]
    documentation: dict[str, str]
    fix_attempts: int
    max_fix_retries: int
    current_agent: str
    status: str
    error_message: str
    project_path: str
    zip_path: str
    preview_url: str
    messages: Annotated[list, add_messages]
