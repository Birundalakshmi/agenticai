"""Fix common JSX issues in LLM-generated React projects."""

import re
from pathlib import Path

_SKIP_PATHS = frozenset({"src/main.jsx", "src/main.js", "src/index.css"})
_SKIP_DIRS = ("data/", "hooks/")

_COMPONENT_RE = re.compile(
    r"(?:^|\n)\s*(?:export\s+)?(?:function|const)\s+([A-Z][A-Za-z0-9_]*)\s*(?:=|\()",
)


def ensure_jsx_exports(source_files: dict[str, str]) -> dict[str, str]:
    """Add missing export default to React components/pages."""
    files = dict(source_files)
    for path, content in list(files.items()):
        if not _should_fix(path):
            continue
        fixed = _ensure_default_export(content, path)
        if fixed != content:
            files[path] = fixed
    return files


def _should_fix(path: str) -> bool:
    normalized = path.replace("\\", "/")
    if normalized in _SKIP_PATHS:
        return False
    if any(part in normalized for part in _SKIP_DIRS):
        return False
    return normalized.endswith((".jsx", ".js")) and normalized.startswith("src/")


def _ensure_default_export(content: str, filepath: str) -> str:
    if not content.strip():
        return content
    if re.search(r"export\s+default\s+", content):
        return _split_minified_statements(content)

    name = _infer_component_name(content, filepath)
    if not name:
        return _split_minified_statements(content)

    updated = content.rstrip()
    if not updated.endswith(";"):
        updated += "\n"
    updated += f"\nexport default {name}\n"
    return _split_minified_statements(updated)


def _infer_component_name(content: str, filepath: str) -> str | None:
    stem = Path(filepath).stem
    for pattern in (
        rf"\bfunction\s+{re.escape(stem)}\s*\(",
        rf"\bconst\s+{re.escape(stem)}\s*=",
        rf"\bexport\s+function\s+{re.escape(stem)}\s*\(",
    ):
        if re.search(pattern, content):
            return stem

    match = _COMPONENT_RE.search(content)
    return match.group(1) if match else None


def _split_minified_statements(content: str) -> str:
    """Break single-line LLM output into readable lines (imports, exports)."""
    if content.count("\n") > 5:
        return content
    updated = re.sub(r";(\s*)(?=import\s)", ";\n", content)
    updated = re.sub(r";(\s*)(?=export\s+default\s)", ";\n", updated)
    updated = re.sub(r"\}(\s*)(?=export\s+default\s)", "}\n", updated)
    return updated
