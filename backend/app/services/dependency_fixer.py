"""Ensure generated projects have correct npm deps and a working Tailwind CSS pipeline."""

import json
import re

from app.services.jsx_fixer import ensure_jsx_exports

# Versions aligned with the built-in template generator
KNOWN_DEPENDENCIES: dict[str, str] = {
    "react-router-dom": "^6.28.0",
    "react-router": "^6.28.0",
    "axios": "^1.7.9",
    "lucide-react": "^0.460.0",
    "framer-motion": "^11.15.0",
    "react-icons": "^5.4.0",
    "@heroicons/react": "^2.2.0",
}

KNOWN_DEV_DEPENDENCIES: dict[str, str] = {
    "@vitejs/plugin-react": "^4.3.4",
    "autoprefixer": "^10.4.20",
    "postcss": "^8.4.49",
    "tailwindcss": "^3.4.16",
    "vite": "^6.0.3",
}

BASE_DEPENDENCIES: dict[str, str] = {
    "react": "^18.3.1",
    "react-dom": "^18.3.1",
}

IMPORT_RE = re.compile(
    r"""(?:import\s+[^'"]+from\s+|import\s*\(|require\s*\(\s*)['"]((?:@[^/'"]+/[^/'"]+)|[^./'"]+)"""
)

TAILWIND_CLASS_RE = re.compile(
    r'className=["\'][^"\']*(?:'
    r"bg-|text-|flex|grid|p-\d|px-|py-|m-\d|mx-|my-|rounded|shadow|border|w-|h-|gap-|"
    r"items-|justify-|font-|max-w-|min-h-|space-|hover:|md:|lg:)"
)

TAILWIND_CSS = """@tailwind base;
@tailwind components;
@tailwind utilities;
body { margin: 0; font-family: system-ui, -apple-system, sans-serif; -webkit-font-smoothing: antialiased; }
html { scroll-behavior: smooth; }
"""

VITE_CONFIG = """import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], server: { port: 5173, host: true } })
"""

TAILWIND_CONFIG = """/** @type {import('tailwindcss').Config} */
export default { content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'], theme: { extend: {} }, plugins: [] }
"""

POSTCSS_CONFIG = "export default { plugins: { tailwindcss: {}, autoprefixer: {} } }\n"

DEFAULT_MAIN_JSX = """import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
import './index.css'
ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode><App /></React.StrictMode>
)
"""

DEFAULT_INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Generated Site</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
"""

# Local import paths LLMs sometimes mistake for npm packages
_LOCAL_MODULE_NAMES = frozenset(
    {
        "app", "api", "assets", "components", "context", "data", "hooks",
        "lib", "pages", "services", "store", "styles", "utils",
    }
)


def ensure_project_dependencies(
    source_files: dict[str, str],
    project_name: str = "",
) -> dict[str, str]:
    """Patch package.json, Tailwind pipeline, and entry files for a working build."""
    files = dict(source_files)
    uses_tailwind = _uses_tailwind(files)
    imported = _collect_imported_packages(files)
    if _uses_router(files):
        imported.add("react-router-dom")

    files["package.json"] = _fix_package_json(
        files.get("package.json", ""),
        imported,
        uses_tailwind,
        project_name=project_name,
    )

    main_src = files.get("src/main.jsx") or files.get("src/main.js") or ""
    fixed_main = _fix_main_jsx(main_src, files, uses_tailwind)
    files["src/main.jsx"] = fixed_main if fixed_main.strip() else DEFAULT_MAIN_JSX

    if uses_tailwind:
        files["postcss.config.js"] = _ensure_postcss_config(files.get("postcss.config.js", ""))
        files["tailwind.config.js"] = _ensure_tailwind_config(files.get("tailwind.config.js", ""))
        files["src/index.css"] = _ensure_index_css(files.get("src/index.css", ""))
        if "vite.config.ts" not in files:
            files["vite.config.js"] = _ensure_vite_config(files.get("vite.config.js", ""))

    if "index.html" in files:
        files["index.html"] = _fix_index_html(files["index.html"])
    elif uses_tailwind or "src/App.jsx" in files:
        files["index.html"] = DEFAULT_INDEX_HTML

    return ensure_jsx_exports(files)


def _uses_router(files: dict[str, str]) -> bool:
    return any(
        "react-router-dom" in content or "react-router" in content
        for path, content in files.items()
        if path.endswith((".js", ".jsx", ".ts", ".tsx"))
    )


def _uses_tailwind(files: dict[str, str]) -> bool:
    if "tailwindcss" in files.get("package.json", ""):
        return True
    for path, content in files.items():
        if path.endswith((".jsx", ".js", ".tsx", ".html")) and TAILWIND_CLASS_RE.search(content):
            return True
    return False


def _collect_imported_packages(files: dict[str, str]) -> set[str]:
    packages: set[str] = set()
    for path, content in files.items():
        if not path.endswith((".js", ".jsx", ".ts", ".tsx")):
            continue
        for match in IMPORT_RE.finditer(content):
            pkg = match.group(1).split("/")[0]
            if pkg.startswith("@"):
                # @scope/name — keep two segments
                parts = match.group(1).split("/")
                pkg = "/".join(parts[:2]) if len(parts) >= 2 else match.group(1)
            if _is_valid_npm_package(pkg):
                packages.add(pkg)
    packages.discard("react")
    packages.discard("react-dom")
    return packages


def _uses_commonjs(content: str) -> bool:
    return "module.exports" in content or "require(" in content


def _ensure_postcss_config(raw: str) -> str:
    if raw.strip() and not _uses_commonjs(raw) and "export default" in raw:
        return raw
    return POSTCSS_CONFIG


def _ensure_tailwind_config(raw: str) -> str:
    if raw.strip() and not _uses_commonjs(raw) and "export default" in raw and "content:" in raw:
        return raw
    return TAILWIND_CONFIG


def _ensure_vite_config(raw: str) -> str:
    if (
        raw.strip()
        and not _uses_commonjs(raw)
        and "export default" in raw
        and "@vitejs/plugin-react" in raw
    ):
        return raw
    return VITE_CONFIG


def _ensure_index_css(raw: str) -> str:
    if not raw.strip():
        return TAILWIND_CSS
    if "@tailwind base" not in raw:
        return TAILWIND_CSS.rstrip() + "\n\n" + raw
    return raw


def _fix_index_html(raw: str) -> str:
    """Remove broken local CSS links; Vite loads Tailwind via main.jsx import."""
    updated = re.sub(
        r"<link[^>]+href=[\"'](?!https?://)[^\"']*\.css[\"'][^>]*>\s*",
        "",
        raw,
        flags=re.IGNORECASE,
    )
    if "/src/main.jsx" not in updated and "/src/main.tsx" not in updated:
        updated = updated.replace(
            "</body>",
            '    <script type="module" src="/src/main.jsx"></script>\n  </body>',
        )
    return updated


def _sanitize_package_name(name: str) -> str:
    slug = re.sub(r"[^a-z0-9_-]", "-", (name or "generated-site").lower())
    slug = re.sub(r"-+", "-", slug).strip("-")
    if not slug or not re.match(r"^[a-z0-9]", slug):
        slug = f"site-{slug}" if slug else "generated-site"
    return slug[:214]


def _is_valid_npm_package(name: str) -> bool:
    if not name or name.lower() in _LOCAL_MODULE_NAMES:
        return False
    if name.startswith("@"):
        scope, _, pkg = name.partition("/")
        if not pkg:
            return False
        return bool(
            re.match(r"^@[a-z0-9][a-z0-9._-]*$", scope, re.I)
            and re.match(r"^[a-z0-9][a-z0-9._-]*$", pkg, re.I)
        )
    return bool(re.match(r"^[a-z0-9][a-z0-9._-]*$", name, re.I))


def _fix_package_json(
    raw: str,
    imported: set[str],
    uses_tailwind: bool = True,
    project_name: str = "",
) -> str:
    try:
        pkg = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        pkg = {}

    deps: dict[str, str] = dict(pkg.get("dependencies") or {})
    dev_deps: dict[str, str] = dict(pkg.get("devDependencies") or {})

    # Move build tools out of runtime dependencies
    for name in list(deps.keys()):
        if name in KNOWN_DEV_DEPENDENCIES:
            dev_deps[name] = deps.pop(name)

    # Drop bogus local paths and invalid names LLMs add as dependencies
    deps = {k: v for k, v in deps.items() if _is_valid_npm_package(k) and k not in KNOWN_DEV_DEPENDENCIES}
    dev_deps = {k: v for k, v in dev_deps.items() if _is_valid_npm_package(k)}

    # Add only known optional runtime packages detected in imports
    for name in imported:
        if name in KNOWN_DEPENDENCIES and _is_valid_npm_package(name):
            deps[name] = KNOWN_DEPENDENCIES[name]

    # Pin tested versions — always override LLM guesses like vite@3 or tailwind in deps
    deps.update(BASE_DEPENDENCIES)
    if uses_tailwind:
        dev_deps.update(KNOWN_DEV_DEPENDENCIES)

    name = project_name or pkg.get("name", "generated-site")
    fixed = {
        "name": _sanitize_package_name(name),
        "private": True,
        "version": "1.0.0",
        "type": "module",
        "scripts": {
            "dev": "vite",
            "build": "vite build",
            "preview": "vite preview",
        },
        "dependencies": deps,
        "devDependencies": dev_deps,
    }
    return json.dumps(fixed, indent=2)


def _fix_main_jsx(raw: str, files: dict[str, str], uses_tailwind: bool = True) -> str:
    if not raw.strip():
        return raw

    updated = raw

    if uses_tailwind and not re.search(r"""import\s+['"]\./index\.css['"]""", updated):
        last_import = None
        for match in re.finditer(r"^import .+$", updated, flags=re.MULTILINE):
            last_import = match
        insert = "import './index.css'\n"
        if last_import:
            pos = last_import.end()
            updated = updated[:pos] + "\n" + insert + updated[pos:]
        else:
            updated = insert + updated

    uses_router = any(
        "react-router-dom" in content
        for path, content in files.items()
        if path.endswith((".js", ".jsx")) and path != "src/main.jsx"
    )
    has_router_in_main = "react-router-dom" in raw or "BrowserRouter" in raw
    app_has_router = "BrowserRouter" in files.get("src/App.jsx", "")

    # React 18: replace legacy ReactDOM.render with createRoot
    if "ReactDOM.render(" in updated and "createRoot" not in updated:
        if "react-dom/client" not in updated:
            updated = updated.replace(
                "import ReactDOM from 'react-dom'",
                "import ReactDOM from 'react-dom/client'",
            ).replace(
                'import ReactDOM from "react-dom"',
                'import ReactDOM from "react-dom/client"',
            )
        updated = re.sub(
            r"ReactDOM\.render\(\s*([\s\S]*?)\s*,\s*document\.getElementById\(['\"]root['\"]\)\s*\)",
            r"ReactDOM.createRoot(document.getElementById('root')).render(\1)",
            updated,
            count=1,
        )

    # Wrap with BrowserRouter only when App.jsx does not already provide it
    if uses_router and not has_router_in_main and not app_has_router:
        if "import { BrowserRouter }" not in updated:
            updated = "import { BrowserRouter } from 'react-router-dom'\n" + updated
        updated = updated.replace(
            "<App />",
            "<BrowserRouter><App /></BrowserRouter>",
        )

    return updated
