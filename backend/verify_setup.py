"""Quick sanity checks before running the full project."""
import asyncio
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from app.config import settings
from app.llm_mode import is_groq_configured, llm_mode, llm_provider
from app.services.dependency_fixer import ensure_project_dependencies
from app.templates.site_generator import generate_rich_site


def check_imports():
    from app.main import app  # noqa: F401
    from app.graph.workflow import run_pipeline  # noqa: F401

    print("imports: OK")


def check_llm_config():
    print(f"llm_provider: {llm_provider()}")
    print(f"llm_mode: {llm_mode()}")
    print(f"groq_configured: {is_groq_configured()}")
    if llm_mode() != "off" and llm_provider() == "off":
        print("WARN: LLM_MODE is on but no valid API key found")


def check_template_pipeline():
    req = {
        "project_name": "test-restaurant-site",
        "title": "Test Restaurant",
        "pages": [{"name": "Home", "route": "/"}, {"name": "Contact", "route": "/contact"}],
        "features": ["menu", "contact form"],
    }
    ui = {"theme": {"primary_color": "#0ea5e9"}, "layout": "modern"}
    files = ensure_project_dependencies(
        generate_rich_site(req, ui, "restaurant website"),
        project_name="test-restaurant-site",
    )
    pkg = json.loads(files["package.json"])
    assert pkg["name"] == "test-restaurant-site"
    assert "@tailwind base" in files["src/index.css"]
    assert "export default" in files["postcss.config.js"]
    assert "module.exports" not in files["postcss.config.js"]
    assert "react-router-dom" in pkg["dependencies"]
    assert "vite" in pkg["devDependencies"]
    print("template pipeline: OK")
    return files


def check_npm_build(files: dict[str, str]):
    node = shutil.which("node")
    npm = shutil.which("npm")
    if not node or not npm:
        print("npm build: SKIPPED (Node.js not found)")
        return

    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        for rel, content in files.items():
            path = base / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")

        install = subprocess.run(
            [npm, "install", "--no-audit"],
            cwd=base,
            capture_output=True,
            text=True,
            shell=sys.platform == "win32",
            timeout=180,
        )
        if install.returncode != 0:
            raise RuntimeError(f"npm install failed:\n{install.stderr[-800:]}")

        build = subprocess.run(
            [npm, "run", "build"],
            cwd=base,
            capture_output=True,
            text=True,
            shell=sys.platform == "win32",
            timeout=120,
        )
        if build.returncode != 0:
            raise RuntimeError(f"npm run build failed:\n{build.stderr[-800:]}")

    print("npm install + build: OK")


def check_jsx_exports():
    from app.services.jsx_fixer import ensure_jsx_exports

    broken = {
        "src/App.jsx": "import React from 'react';function App() { return <div>Hi</div>; }",
        "src/components/Navbar.jsx": "import React from 'react';function Navbar() { return <nav />; }",
    }
    fixed = ensure_jsx_exports(broken)
    assert "export default App" in fixed["src/App.jsx"]
    assert "export default Navbar" in fixed["src/components/Navbar.jsx"]
    print("jsx exports: OK")


def check_broken_llm_output_fix():
    broken = {
        "package.json": json.dumps(
            {
                "name": "School Leave System",
                "type": "module",
                "dependencies": {"react": "^18.2.0", "tailwindcss": "^3.1.8", "vite": "^3.1.0"},
            }
        ),
        "postcss.config.js": "module.exports = { plugins: { tailwindcss: {}, autoprefixer: {} } }",
        "tailwind.config.js": "module.exports = { content: ['./src/**/*.{js,jsx}'], theme: { extend: {} } }",
        "src/App.jsx": (
            'import { BrowserRouter, Routes, Route } from "react-router-dom"\n'
            'export default () => <div className="bg-blue-500 p-4 text-white">Hi</div>'
        ),
        "index.html": '<link rel="stylesheet" href="/styles.css"><div id="root"></div>',
    }
    fixed = ensure_project_dependencies(broken, project_name="school-leave-system")
    pkg = json.loads(fixed["package.json"])
    assert pkg["name"] == "school-leave-system"
    assert "react-router-dom" in pkg["dependencies"]
    assert "module.exports" not in fixed["postcss.config.js"]
    assert "import './index.css'" in fixed["src/main.jsx"]
    print("LLM output repair: OK")
    return fixed


def main():
    check_imports()
    check_llm_config()
    check_jsx_exports()
    files = check_template_pipeline()
    broken_fixed = check_broken_llm_output_fix()
    check_npm_build(broken_fixed)
    print("\nAll checks passed. Projects path:", settings.projects_path)


if __name__ == "__main__":
    main()
