import json
from pathlib import Path

from app.agents.base import update_state
from app.llm_mode import use_llm
from app.graph.state import AgentState
from app.llm import extract_json, invoke_llm
from app.services.dependency_fixer import ensure_project_dependencies

SYSTEM_PROMPT = """You are a Fix Agent for an autonomous software development team.
Analyze test errors and fix the source code.

Return ONLY valid JSON:
{
  "files": {
    "relative/path/to/file": "complete corrected file content"
  },
  "fixes_applied": ["description of each fix"]
}

RULES:
1. Only return files that need changes
2. Provide COMPLETE file contents, not diffs
3. Fix all reported errors
4. Maintain existing functionality
5. Do not introduce new dependencies unless necessary
6. Use export default in config files (ESM), never module.exports
7. package.json name must be lowercase kebab-case"""


async def fix_agent(state: AgentState) -> dict:
    test_report = state.get("test_report", {})
    source_files = state.get("source_files", {})
    fix_attempts = state.get("fix_attempts", 0) + 1

    errors = test_report.get("errors", [])
    if not errors:
        return update_state(
            state,
            fix_attempts=fix_attempts,
            current_agent="fix",
            status="no_fixes_needed",
        )

    error_summary = "\n".join(
        f"- [{e.get('type', 'error')}] {e.get('file', 'unknown')}: {e.get('message', '')}"
        for e in errors[:MAX_ERRORS_FOR_FIX]
    )

    relevant_files = _gather_relevant_files(source_files, errors)

    if use_llm("fix"):
        try:
            response = await invoke_llm(
                SYSTEM_PROMPT,
                f"""Errors found during testing:
{error_summary}

Current source files:
{json.dumps(relevant_files, indent=2)}

Fix all errors and return corrected files.""",
                temperature=0.1,
            )
            result = extract_json(response)
            fixed_files = result.get("files", {})
        except Exception:
            fixed_files = _apply_basic_fixes(source_files, errors)
    else:
        fixed_files = _apply_basic_fixes(source_files, errors)

    project_name = state.get("requirement_doc", {}).get("project_name", "")
    updated_files = ensure_project_dependencies(
        {**source_files, **fixed_files},
        project_name=project_name,
    )
    project_path = state.get("project_path", "")
    if project_path:
        changed = {k: v for k, v in updated_files.items() if source_files.get(k) != v}
        if any(e.get("type") == "build" for e in errors):
            for key in (
                "package.json",
                "postcss.config.js",
                "tailwind.config.js",
                "vite.config.js",
                "src/main.jsx",
                "src/index.css",
                "index.html",
            ):
                if key in updated_files:
                    changed[key] = updated_files[key]
        if changed:
            _write_fixed_files(project_path, changed)

    return update_state(
        state,
        source_files=updated_files,
        fix_attempts=fix_attempts,
        current_agent="fix",
        status="code_fixed",
    )


MAX_ERRORS_FOR_FIX = 15


def _gather_relevant_files(source_files: dict, errors: list) -> dict:
    relevant = {}
    error_files = {e.get("file", "") for e in errors}
    for path, content in source_files.items():
        if path in error_files or any(path.endswith(f) for f in error_files if f):
            relevant[path] = content
    if not relevant and source_files:
        relevant = dict(list(source_files.items())[:5])
    return relevant


def _write_fixed_files(project_path: str, fixed_files: dict) -> None:
    base = Path(project_path)
    for rel_path, content in fixed_files.items():
        file_path = base / rel_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")


def _apply_basic_fixes(source_files: dict, errors: list) -> dict:
    fixed = {}
    for error in errors:
        file_path = error.get("file", "")
        if file_path and file_path in source_files:
            content = source_files[file_path]
            msg = error.get("message", "").lower()
            if "unexpected token" in msg or "syntax" in msg:
                content = content.replace(";;", ";").replace(",,", ",")
            if "missing" in msg and "package.json" in file_path:
                continue
            fixed[file_path] = content
    return fixed
