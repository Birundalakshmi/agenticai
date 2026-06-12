import json
import logging
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.graph.workflow import run_pipeline
from app.llm import invoke_llm, extract_json
from app.models.project import Project
from app.services.preview import start_preview, stop_preview
from app.services.zip_export import create_project_zip

logger = logging.getLogger(__name__)

router = APIRouter()

_ws_connections: dict[str, list[WebSocket]] = {}


class GenerateRequest(BaseModel):
    request: str
    parent_id: str | None = None


class ChatRequest(BaseModel):
    message: str
    project_id: str | None = None


class ProjectResponse(BaseModel):
    id: str
    user_request: str
    status: str
    current_agent: str
    requirement_doc: dict | None = None
    ui_design: dict | None = None
    test_report: dict | None = None
    documentation: dict | None = None
    project_path: str = ""
    zip_path: str = ""
    preview_url: str = ""
    fix_attempts: int = 0
    error_message: str = ""


async def _broadcast(project_id: str, data: dict):
    connections = _ws_connections.get(project_id, [])
    dead = []
    for ws in connections:
        try:
            await ws.send_json(data)
        except Exception:
            dead.append(ws)
    for ws in dead:
        connections.remove(ws)


async def _update_project(session: AsyncSession, project_id: str, state: dict):
    result = await session.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if not project:
        return

    project.status = state.get("status", project.status)
    project.current_agent = state.get("current_agent", project.current_agent)
    project.requirement_doc = json.dumps(state.get("requirement_doc", {}))
    project.ui_design = json.dumps(state.get("ui_design", {}))
    project.test_report = json.dumps(state.get("test_report", {}))
    project.documentation = json.dumps(state.get("documentation", {}))
    project.project_path = state.get("project_path", project.project_path)
    project.zip_path = state.get("zip_path", project.zip_path)
    project.preview_url = state.get("preview_url", project.preview_url)
    project.fix_attempts = state.get("fix_attempts", 0)
    project.error_message = state.get("error_message", "")
    await session.commit()


async def _run_generation(project_id: str, user_request: str, parent_id: str | None = None):
    from app.database import async_session

    async def on_status(data: dict):
        try:
            await _broadcast(project_id, data)
            async with async_session() as session:
                result = await session.execute(select(Project).where(Project.id == project_id))
                project = result.scalar_one_or_none()
                if project:
                    if data.get("agent") not in ("complete", "error"):
                        project.current_agent = data.get("agent", project.current_agent)
                        project.status = data.get("status", project.status)
                        project.fix_attempts = data.get("fix_attempts", project.fix_attempts)
                    if data.get("agent") == "error" or data.get("status") == "failed":
                        project.status = "failed"
                        project.error_message = data.get("error") or data.get("error_message", "")
                    await session.commit()
        except Exception:
            pass

    async with async_session() as session:
        result = await run_pipeline(project_id, user_request, on_status=on_status, parent_id=parent_id)
        await _update_project(session, project_id, result)
        await _broadcast(
            project_id,
            {
                "project_id": project_id,
                "agent": "complete",
                "status": result.get("status", "completed"),
                "preview_url": result.get("preview_url", ""),
            },
        )


@router.post("/generate", response_model=ProjectResponse)
async def generate_project(
    body: GenerateRequest,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_session),
):
    if not body.request.strip():
        raise HTTPException(status_code=400, detail="Request cannot be empty")

    project = Project(user_request=body.request.strip(), status="queued")
    session.add(project)
    await session.commit()
    await session.refresh(project)

    background_tasks.add_task(_run_generation, project.id, project.user_request, body.parent_id)

    return _to_response(project)


@router.post("/chat")
async def chat_endpoint(
    body: ChatRequest,
    session: AsyncSession = Depends(get_session)
):
    project_request = ""
    if body.project_id:
        try:
            result = await session.execute(select(Project).where(Project.id == body.project_id))
            project = result.scalar_one_or_none()
            if project:
                project_request = project.user_request
        except Exception as e:
            logger.error(f"Error fetching project {body.project_id}: {e}")

    system_prompt = (
        "You are the AI Chat Orchestrator for an autonomous software development platform.\n"
        "The user is talking to you about their project.\n"
    )
    if project_request:
        system_prompt += f"The active project description is: \"{project_request}\".\n"
    else:
        system_prompt += "There is currently no active project created yet.\n"

    system_prompt += (
        "Analyze the user's message. If they want to update, change, modify, add, or fix something in their project (or create a new one if no project exists), "
        "set is_update_request to true and provide a clear, concise suggested_update_prompt representing their request.\n"
        "If they are just asking a general question, explaining something, or chatting, set is_update_request to false.\n\n"
        "You MUST respond ONLY with a JSON object. No other text or markdown fences outside the JSON object. "
        "The JSON object must have exactly these keys:\n"
        "- \"response\": (string) Your markdown-formatted response message to the user.\n"
        "- \"is_update_request\": (boolean) True if they want to modify/update the project, false otherwise.\n"
        "- \"suggested_update_prompt\": (string or null) The concise, clear instruction for the update, e.g. \"Add a dark mode toggle button\" or \"Change background to dark blue\".\n"
    )

    try:
        raw_response = await invoke_llm(system_prompt, body.message, temperature=0.3)
        data = extract_json(raw_response)
        return {
            "response": data.get("response", "I understand."),
            "is_update_request": data.get("is_update_request", False),
            "suggested_update_prompt": data.get("suggested_update_prompt", None)
        }
    except Exception as e:
        logger.error(f"Chat LLM invocation failed: {e}")
        # Robust fallback
        msg_lower = body.message.lower()
        is_update = any(k in msg_lower for k in ["add", "change", "update", "fix", "modify", "remove", "make", "create", "style", "design"])
        return {
            "response": f"I received your message: \"{body.message}\". Let me know if you would like me to apply this update to your project.",
            "is_update_request": is_update,
            "suggested_update_prompt": body.message
        }


@router.get("/projects", response_model=list[ProjectResponse])
async def list_projects(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(Project).order_by(Project.created_at.desc()))
    projects = result.scalars().all()
    return [_to_response(p) for p in projects]


@router.get("/projects/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: str, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return _to_response(project)


@router.post("/projects/{project_id}/preview")
async def launch_preview(project_id: str, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if not project.project_path or not Path(project.project_path).exists():
        raise HTTPException(status_code=400, detail="Project files not ready yet")

    preview = await start_preview(project.project_path, project_id)
    if not preview.get("success"):
        raise HTTPException(status_code=500, detail=preview.get("message", "Preview failed"))

    project.preview_url = preview["url"]
    await session.commit()

    return {
        "success": True,
        "preview_url": preview["url"],
        "port": preview.get("port", 0),
        "message": preview.get("message", ""),
    }


@router.delete("/projects/{project_id}/preview")
async def stop_project_preview(project_id: str):
    await stop_preview(project_id)
    return {"success": True}


@router.get("/projects/{project_id}/files")
async def get_project_files(project_id: str, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if not project or not project.project_path:
        raise HTTPException(status_code=404, detail="Project files not found")

    base = Path(project.project_path)
    if not base.exists():
        raise HTTPException(status_code=404, detail="Project directory not found")

    files = {}
    skip = {"node_modules", ".git", "dist", "__pycache__"}
    for path in base.rglob("*"):
        if path.is_file() and not any(p in path.parts for p in skip):
            rel = str(path.relative_to(base)).replace("\\", "/")
            try:
                files[rel] = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                files[rel] = "[binary file]"

    return {"project_id": project_id, "files": files}


@router.get("/projects/{project_id}/download")
async def download_project(project_id: str, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    zip_path = project.zip_path
    if not zip_path or not Path(zip_path).exists():
        if project.project_path and Path(project.project_path).exists():
            zip_path = create_project_zip(project.project_path)
            project.zip_path = zip_path
            await session.commit()
        else:
            raise HTTPException(status_code=404, detail="ZIP file not available")

    return FileResponse(
        zip_path,
        media_type="application/zip",
        filename=Path(zip_path).name,
    )


@router.websocket("/ws/{project_id}")
async def websocket_endpoint(websocket: WebSocket, project_id: str):
    await websocket.accept()
    _ws_connections.setdefault(project_id, []).append(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        conns = _ws_connections.get(project_id, [])
        if websocket in conns:
            conns.remove(websocket)


def _to_response(project: Project) -> ProjectResponse:
    return ProjectResponse(
        id=project.id,
        user_request=project.user_request,
        status=project.status,
        current_agent=project.current_agent,
        requirement_doc=_safe_json(project.requirement_doc),
        ui_design=_safe_json(project.ui_design),
        test_report=_safe_json(project.test_report),
        documentation=_safe_json(project.documentation),
        project_path=project.project_path,
        zip_path=project.zip_path,
        preview_url=project.preview_url,
        fix_attempts=project.fix_attempts,
        error_message=project.error_message,
    )


def _safe_json(text: str) -> dict:
    try:
        return json.loads(text) if text else {}
    except json.JSONDecodeError:
        return {}
