from typing import Any

from app.graph.state import AgentState


def update_state(state: AgentState, **kwargs: Any) -> dict[str, Any]:
    return {**kwargs, "current_agent": kwargs.get("current_agent", state.get("current_agent", ""))}
