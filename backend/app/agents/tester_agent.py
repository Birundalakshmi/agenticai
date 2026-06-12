from app.agents.base import update_state
from app.graph.state import AgentState
from app.services.project_runner import validate_project

MAX_ERRORS_IN_REPORT = 20


async def tester_agent(state: AgentState) -> dict:
    project_path = state.get("project_path", "")
    source_files = state.get("source_files", {})

    report = await validate_project(project_path, source_files)

    status = "tests_passed" if report["passed"] else "tests_failed"

    return update_state(
        state,
        test_report=report,
        current_agent="tester",
        status=status,
    )
