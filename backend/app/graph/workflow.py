import logging
import traceback
from typing import Any, Callable, Awaitable

from langgraph.graph import END, StateGraph

logger = logging.getLogger(__name__)

from app.agents.developer_agent import developer_agent
from app.agents.documentation_agent import documentation_agent
from app.agents.fix_agent import fix_agent
from app.agents.requirement_agent import requirement_agent
from app.agents.tester_agent import tester_agent
from app.agents.ui_designer_agent import ui_designer_agent
from app.config import settings
from app.graph.state import AgentState
from app.services.preview import start_preview
from app.services.zip_export import create_project_zip

StatusCallback = Callable[[dict[str, Any]], Awaitable[None]] | None


def _should_fix(state: AgentState) -> str:
    test_report = state.get("test_report", {})
    fix_attempts = state.get("fix_attempts", 0)
    max_retries = state.get("max_fix_retries", settings.max_fix_retries)

    if test_report.get("passed"):
        return "document"
    if fix_attempts >= max_retries:
        return "document"
    return "fix"


def build_workflow():
    graph = StateGraph(AgentState)

    graph.add_node("requirement", requirement_agent)
    graph.add_node("ui_designer", ui_designer_agent)
    graph.add_node("developer", developer_agent)
    graph.add_node("tester", tester_agent)
    graph.add_node("fix", fix_agent)
    graph.add_node("write_docs", documentation_agent)
    graph.add_node("finalize", _finalize_node)

    graph.set_entry_point("requirement")
    graph.add_edge("requirement", "ui_designer")
    graph.add_edge("ui_designer", "developer")
    graph.add_edge("developer", "tester")
    graph.add_conditional_edges(
        "tester",
        _should_fix,
        {"fix": "fix", "document": "write_docs"},
    )
    graph.add_edge("fix", "tester")
    graph.add_edge("write_docs", "finalize")
    graph.add_edge("finalize", END)

    return graph.compile()


async def _finalize_node(state: AgentState) -> dict:
    project_path = state.get("project_path", "")
    project_id = state.get("project_id", "")
    zip_path = ""
    preview_url = ""

    if project_path:
        try:
            zip_path = create_project_zip(project_path)
        except Exception:
            pass

        preview_result = await start_preview(project_path, project_id)
        if preview_result.get("success"):
            preview_url = preview_result.get("url", "")

    test_report = state.get("test_report", {})
    final_status = "completed" if test_report.get("passed") else "completed_with_warnings"

    return {
        "status": final_status,
        "current_agent": "finalize",
        "zip_path": zip_path,
        "preview_url": preview_url,
    }


workflow = build_workflow()


AGENT_ORDER = [
    "requirement",
    "ui_designer",
    "developer",
    "tester",
    "fix",
    "write_docs",
    "finalize",
]


async def run_pipeline(
    project_id: str,
    user_request: str,
    on_status: StatusCallback = None,
    parent_id: str | None = None,
) -> AgentState:
    parent_req_doc = {}
    parent_ui_design = {}
    parent_path = ""

    if parent_id:
        try:
            from app.database import async_session
            from app.models.project import Project
            from sqlalchemy import select
            import json
            import shutil
            from pathlib import Path

            async with async_session() as session:
                parent_result = await session.execute(select(Project).where(Project.id == parent_id))
                parent_project = parent_result.scalar_one_or_none()
                if parent_project:
                    if parent_project.requirement_doc:
                        try:
                            parent_req_doc = json.loads(parent_project.requirement_doc)
                        except Exception:
                            pass
                    if parent_project.ui_design:
                        try:
                            parent_ui_design = json.loads(parent_project.ui_design)
                        except Exception:
                            pass
                    parent_path = parent_project.project_path

                    # Perform file copy
                    if parent_path and Path(parent_path).exists():
                        project_name = parent_req_doc.get("project_name", f"project-{project_id[:8]}")
                        new_project_path = settings.projects_path / project_id / project_name
                        new_project_path.mkdir(parents=True, exist_ok=True)
                        shutil.copytree(parent_path, new_project_path, dirs_exist_ok=True)
        except Exception as e:
            logger.warning("Failed to load parent project state: %s", e)

    initial_state: AgentState = {
        "project_id": project_id,
        "user_request": user_request,
        "requirement_doc": parent_req_doc,
        "ui_design": parent_ui_design,
        "source_files": {},
        "test_report": {},
        "documentation": {},
        "fix_attempts": 0,
        "max_fix_retries": settings.max_fix_retries,
        "current_agent": "starting",
        "status": "running",
        "error_message": "",
        "project_path": str(settings.projects_path / project_id / parent_req_doc.get("project_name", f"project-{project_id[:8]}")) if parent_req_doc else "",
        "zip_path": "",
        "preview_url": "",
        "messages": [],
    }

    result = initial_state

    async def notify(node_name: str, state: dict):
        if on_status:
            await on_status(
                {
                    "project_id": project_id,
                    "agent": node_name,
                    "status": state.get("status", "running"),
                    "fix_attempts": state.get("fix_attempts", 0),
                }
            )

    nodes_map = {
        "requirement": requirement_agent,
        "ui_designer": ui_designer_agent,
        "developer": developer_agent,
        "tester": tester_agent,
        "fix": fix_agent,
        "documentation": documentation_agent,
        "finalize": _finalize_node,
    }

    state = dict(initial_state)

    try:
        state = {**state, **(await requirement_agent(state))}
        await notify("requirement", state)

        state = {**state, **(await ui_designer_agent(state))}
        await notify("ui_designer", state)

        state = {**state, **(await developer_agent(state))}
        await notify("developer", state)

        while True:
            state = {**state, **(await tester_agent(state))}
            await notify("tester", state)

            next_step = _should_fix(state)
            if next_step == "document":
                break

            state = {**state, **(await fix_agent(state))}
            await notify("fix", state)

        state = {**state, **(await documentation_agent(state))}
        await notify("write_docs", state)

        state = {**state, **(await _finalize_node(state))}
        await notify("finalize", state)

        result = state
    except Exception as e:
        error_msg = str(e).strip() or f"{type(e).__name__}: pipeline step failed"
        logger.error("Pipeline failed at %s: %s", state.get("current_agent"), error_msg)
        logger.debug(traceback.format_exc())
        result = {
            **state,
            "status": "failed",
            "error_message": error_msg,
            "current_agent": state.get("current_agent", "unknown"),
        }
        if on_status:
            await on_status(
                {
                    "project_id": project_id,
                    "agent": "error",
                    "status": "failed",
                    "error": error_msg,
                }
            )

    return result
