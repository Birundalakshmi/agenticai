import json
import logging
from pathlib import Path

from app.agents.base import update_state
from app.config import settings
from app.llm_mode import use_llm
from app.graph.state import AgentState
from app.llm import extract_json, invoke_llm
from app.services.dependency_fixer import ensure_project_dependencies
from app.templates.site_generator import generate_rich_site

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a Developer Agent for an autonomous software development team.
Generate a complete, working website project based on requirements and UI design.

Return ONLY valid JSON with this structure:
{
  "files": {
    "relative/path/to/file": "file content as string"
  }
}

RULES:
1. Use React + Vite + Tailwind CSS for frontend projects
2. Include package.json, vite.config.js, tailwind.config.js, postcss.config.js, index.html
3. Use functional React components with hooks
4. Create src/App.jsx, src/main.jsx, src/index.css with Tailwind directives
5. Create reusable components in src/components/ and pages in src/pages/
6. All code must be complete and runnable - no placeholders or TODOs
7. File paths use forward slashes
8. Every file value MUST be a plain string (not an object)
9. Include rich content: hero sections, feature cards, testimonials, contact forms
10. If you use react-router-dom (Routes, Route, Link, BrowserRouter), you MUST add it to package.json dependencies: "react-router-dom": "^6.28.0"
11. Use React 18 createRoot in src/main.jsx (import from 'react-dom/client'), NOT legacy ReactDOM.render
12. Put tailwindcss, vite, postcss in devDependencies — not dependencies
13. src/index.css MUST start with @tailwind base; @tailwind components; @tailwind utilities;
14. src/main.jsx MUST include import './index.css' — do NOT link CSS from index.html
15. package.json must have "type": "module" — use export default in vite/tailwind/postcss configs, NEVER module.exports
16. package.json "name" must be lowercase kebab-case (e.g. school-leave-system), no spaces
17. EVERY .jsx file (App, components, pages) MUST end with export default ComponentName
18. CRITICAL: Do NOT generate empty page skeletons, minimal divs, or simple placeholder headers. Every page in src/pages/ must render a fully realized, beautiful, query-relevant layout with rich interactive components, real descriptive texts (no lorem ipsum), search/filter lists, interactive forms (with local state), buttons, and detailed responsive styled grids/cards.
19. Ensure the application looks premium, modern, and complete. Style components using premium Tailwind CSS classes, appropriate custom colors/gradients, shadows, hover animations, and realistic mock data matching the requested domain.

Generate ALL files needed for a complete working project."""


async def developer_agent(state: AgentState) -> dict:
    requirement_doc = state["requirement_doc"]
    ui_design = state["ui_design"]
    project_id = state["project_id"]
    project_name = requirement_doc.get("project_name", f"project-{project_id[:8]}")

    project_path = settings.projects_path / project_id / project_name
    project_path.mkdir(parents=True, exist_ok=True)

    source_files: dict[str, str] = {}

    # Read existing files if any exist (e.g. copied from parent version)
    existing_files = {}
    if project_path.exists():
        for path in project_path.rglob("*"):
            if path.is_file():
                rel = str(path.relative_to(project_path)).replace("\\", "/")
                if not any(p in path.parts for p in ["node_modules", ".git", "dist", "__pycache__"]):
                    try:
                        existing_files[rel] = path.read_text(encoding="utf-8")
                    except Exception:
                        pass

    if use_llm("developer"):
        try:
            if existing_files:
                prompt_content = f"""Existing Source Codebase:
{json.dumps(existing_files, indent=2)}

Requirements / Update Request:
{json.dumps(requirement_doc, indent=2)}

UI Design:
{json.dumps(ui_design, indent=2)}

Please modify/update the existing source codebase according to the Requirements and Update Request. Return the complete updated codebase containing ALL files (both modified and unmodified ones). Every file must be complete and runnable. Return ONLY valid JSON with the "files" dictionary structure."""
            else:
                from app.templates.content_builder import build_site_content
                site_content = build_site_content(requirement_doc, ui_design, state.get("user_request", ""))
                prompt_content = f"""Requirements:
{json.dumps(requirement_doc, indent=2)}

UI Design:
{json.dumps(ui_design, indent=2)}

Target Mock Data Structure and Text Contents:
{json.dumps(site_content, indent=2)}

Generate the complete source code for this project. Keep React Router Route names and path definitions aligned with the pages in Requirements. Align styling and components with the UI Design."""

            response = await invoke_llm(
                SYSTEM_PROMPT,
                prompt_content,
                temperature=0.2,
            )
            result = extract_json(response)
            raw_files = result.get("files", {})
            source_files = _normalize_files(raw_files)
            if not source_files or len(source_files) < 5:
                raise ValueError("LLM returned insufficient files")
        except Exception as e:
            logger.warning("Developer LLM failed, using template: %s", str(e)[:200])
            source_files = generate_rich_site(requirement_doc, ui_design, state.get("user_request", ""))
    else:
        source_files = generate_rich_site(requirement_doc, ui_design, state.get("user_request", ""))

    source_files = ensure_project_dependencies(source_files, project_name=project_name)

    try:
        _write_files(project_path, source_files)
    except Exception as e:
        logger.warning("File write failed, using template: %s", e)
        source_files = ensure_project_dependencies(
            generate_rich_site(requirement_doc, ui_design, state.get("user_request", "")),
            project_name=project_name,
        )
        _write_files(project_path, source_files)

    return update_state(
        state,
        source_files=source_files,
        project_path=str(project_path),
        current_agent="developer",
        status="code_generated",
    )


def _normalize_files(raw_files: dict) -> dict[str, str]:
    """Ensure all file entries are strings with safe paths."""
    normalized: dict[str, str] = {}
    for path, content in raw_files.items():
        safe_path = str(path).replace("\\", "/").lstrip("/")
        if not safe_path or ".." in safe_path:
            continue
        if isinstance(content, dict):
            content = json.dumps(content, indent=2)
        elif not isinstance(content, str):
            content = str(content)
        normalized[safe_path] = content
    return normalized


def _write_files(project_path: Path, source_files: dict[str, str]) -> None:
    for rel_path, content in source_files.items():
        file_path = project_path / Path(rel_path)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")
