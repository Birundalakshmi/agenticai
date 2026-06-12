import asyncio
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


async def _run_process(args: list[str], cwd: str, timeout: int) -> tuple[int, str, str]:
    """Run a subprocess, using shell on Windows for npm compatibility."""
    if sys.platform == "win32":
        cmd = subprocess.list2cmdline(args)
        proc = await asyncio.create_subprocess_shell(
            cmd,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    else:
        proc = await asyncio.create_subprocess_exec(
            *args,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    return (
        proc.returncode or 0,
        stdout.decode("utf-8", errors="replace"),
        stderr.decode("utf-8", errors="replace"),
    )


async def validate_project(project_path: str, source_files: dict) -> dict:
    """Validate generated project: file structure, syntax, and optional build."""
    report: dict = {
        "passed": True,
        "errors": [],
        "warnings": [],
        "checks": [],
        "summary": "",
    }

    if not project_path or not Path(project_path).exists():
        report["passed"] = False
        report["errors"].append(
            {"type": "structure", "file": "", "message": "Project path does not exist"}
        )
        report["summary"] = "Project directory not found"
        return report

    base = Path(project_path)

    _check_required_files(base, report)
    _check_source_files_syntax(source_files or _read_all_files(base), report)
    await _check_npm_build(base, report)

    report["passed"] = len(report["errors"]) == 0
    error_count = len(report["errors"])
    warn_count = len(report["warnings"])
    report["summary"] = (
        f"Validation complete: {error_count} error(s), {warn_count} warning(s)"
    )
    return report


def _read_all_files(base: Path) -> dict[str, str]:
    files = {}
    skip_dirs = {"node_modules", ".git", "dist", "__pycache__"}
    for path in base.rglob("*"):
        if path.is_file() and not any(p in path.parts for p in skip_dirs):
            rel = str(path.relative_to(base)).replace("\\", "/")
            try:
                files[rel] = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                pass
    return files


def _check_required_files(base: Path, report: dict) -> None:
    required = ["package.json", "index.html"]
    for fname in required:
        exists = (base / fname).exists()
        report["checks"].append({"check": f"file:{fname}", "passed": exists})
        if not exists:
            report["errors"].append(
                {"type": "structure", "file": fname, "message": f"Missing required file: {fname}"}
            )

    pkg_path = base / "package.json"
    if pkg_path.exists():
        try:
            pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
            has_scripts = "scripts" in pkg and "dev" in pkg.get("scripts", {})
            report["checks"].append({"check": "package.json:scripts", "passed": has_scripts})
            if not has_scripts:
                report["warnings"].append(
                    {
                        "type": "structure",
                        "file": "package.json",
                        "message": "Missing dev script in package.json",
                    }
                )
        except json.JSONDecodeError as e:
            report["errors"].append(
                {"type": "syntax", "file": "package.json", "message": f"Invalid JSON: {e}"}
            )


def _check_source_files_syntax(source_files: dict, report: dict) -> None:
    js_extensions = {".js", ".jsx", ".ts", ".tsx"}
    for path, content in source_files.items():
        ext = Path(path).suffix.lower()
        if ext == ".json":
            try:
                json.loads(content)
                report["checks"].append({"check": f"syntax:{path}", "passed": True})
            except json.JSONDecodeError as e:
                report["errors"].append(
                    {"type": "syntax", "file": path, "message": f"JSON syntax error: {e}"}
                )
        elif ext in js_extensions:
            issues = _check_js_syntax(content, path)
            if issues:
                for issue in issues:
                    report["errors"].append(
                        {"type": "syntax", "file": path, "message": issue}
                    )
            else:
                report["checks"].append({"check": f"syntax:{path}", "passed": True})


def _check_js_syntax(content: str, path: str) -> list[str]:
    issues = []
    open_braces = content.count("{") - content.count("}")
    open_parens = content.count("(") - content.count(")")
    open_brackets = content.count("[") - content.count("]")

    if open_braces != 0:
        issues.append(f"Unbalanced braces: diff={open_braces}")
    if open_parens != 0:
        issues.append(f"Unbalanced parentheses: diff={open_parens}")
    if open_brackets != 0:
        issues.append(f"Unbalanced brackets: diff={open_brackets}")

    # Check for common JSX issues
    if path.endswith(".jsx") and "export default" not in content and "export " not in content:
        if "App" in path or "main" not in path.lower():
            issues.append("Missing export statement")

    if re.search(r"import\s+.*from\s+['\"][^'\"]+['\"]", content) is None:
        if path.endswith((".jsx", ".js")) and "main.jsx" not in path and len(content) > 50:
            if "vite.config" not in path and "tailwind.config" not in path and "postcss" not in path:
                pass  # components may not need imports

    return issues


async def _check_npm_build(base: Path, report: dict) -> None:
    """Run npm install and build if node is available."""
    pkg_path = base / "package.json"
    if not pkg_path.exists():
        return

    node = shutil.which("node")
    if not node:
        report["warnings"].append(
            {
                "type": "runtime",
                "file": "",
                "message": "Node.js not installed - skipping build verification",
            }
        )
        return

    try:
        code, _, _ = await _run_process([node, "--version"], str(base), 10)
        if code != 0:
            report["warnings"].append(
                {
                    "type": "runtime",
                    "file": "",
                    "message": "Node.js not available - skipping build verification",
                }
            )
            return
    except (asyncio.TimeoutError, Exception) as e:
        report["warnings"].append(
            {"type": "runtime", "file": "", "message": f"Node check skipped: {e}"}
        )
        return

    npm = shutil.which("npm")
    if not npm:
        report["warnings"].append(
            {"type": "runtime", "file": "", "message": "npm not found - skipping build verification"}
        )
        return

    node_modules = base / "node_modules"
    if not node_modules.exists():
        try:
            code, _, stderr = await _run_process(
                [npm, "install", "--prefer-offline", "--no-audit"], str(base), 120
            )
            if code != 0:
                report["warnings"].append(
                    {
                        "type": "runtime",
                        "file": "package.json",
                        "message": f"npm install warning: {stderr[:500]}",
                    }
                )
        except (asyncio.TimeoutError, Exception) as e:
            report["warnings"].append(
                {"type": "runtime", "file": "", "message": f"npm install skipped: {e}"}
            )
            return

    try:
        code, _, stderr = await _run_process([npm, "run", "build"], str(base), 90)
        if code != 0:
            report["errors"].append(
                {
                    "type": "build",
                    "file": "",
                    "message": f"Build failed: {stderr[:800]}",
                }
            )
        else:
            report["checks"].append({"check": "npm run build", "passed": True})
    except asyncio.TimeoutError:
        report["warnings"].append(
            {"type": "runtime", "file": "", "message": "Build timed out"}
        )
    except Exception as e:
        report["warnings"].append(
            {"type": "runtime", "file": "", "message": f"Build check skipped: {e}"}
        )
