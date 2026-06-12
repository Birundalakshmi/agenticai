import json

from app.agents.base import update_state
from app.llm_mode import use_llm
from app.graph.state import AgentState
from app.llm import invoke_llm

SYSTEM_PROMPT = """You are a Documentation Agent for an autonomous software development team.
Generate comprehensive project documentation.

Return your response as three clearly labeled sections using this exact format:

===README===
(markdown content for README.md)

===INSTALLATION===
(markdown content for INSTALLATION.md)

===ARCHITECTURE===
(markdown content for ARCHITECTURE.md)

Include: project overview, features, tech stack, setup instructions, usage, project structure, and architecture diagram (as ASCII art)."""


async def documentation_agent(state: AgentState) -> dict:
    requirement_doc = state.get("requirement_doc", {})
    ui_design = state.get("ui_design", {})
    test_report = state.get("test_report", {})
    source_files = state.get("source_files", {})

    file_list = list(source_files.keys()) if source_files else []

    if use_llm("documentation"):
        try:
            response = await invoke_llm(
                SYSTEM_PROMPT,
                f"""Project Requirements:
{json.dumps(requirement_doc, indent=2)}

UI Design:
{json.dumps(ui_design, indent=2)}

Test Results: {"PASSED" if test_report.get("passed") else "FAILED"}
Files generated: {', '.join(file_list)}

Generate complete documentation.""",
                temperature=0.3,
            )
            documentation = _parse_documentation(response)
        except Exception:
            documentation = _fallback_documentation(requirement_doc, file_list, test_report)
    else:
        documentation = _fallback_documentation(requirement_doc, file_list, test_report)

    project_path = state.get("project_path", "")
    if project_path:
        from pathlib import Path

        base = Path(project_path)
        for filename, content in documentation.items():
            (base / filename).write_text(content, encoding="utf-8")

    return update_state(
        state,
        documentation=documentation,
        current_agent="write_docs",
        status="documentation_complete",
    )


def _parse_documentation(response: str) -> dict[str, str]:
    sections = {"README.md": "", "INSTALLATION.md": "", "ARCHITECTURE.md": ""}
    markers = {
        "===README===": "README.md",
        "===INSTALLATION===": "INSTALLATION.md",
        "===ARCHITECTURE===": "ARCHITECTURE.md",
    }

    current_key = None
    lines = response.split("\n")
    content_lines: dict[str, list[str]] = {k: [] for k in sections}

    for line in lines:
        matched = False
        for marker, key in markers.items():
            if marker in line:
                current_key = key
                matched = True
                break
        if not matched and current_key:
            content_lines[current_key].append(line)

    for key in sections:
        text = "\n".join(content_lines[key]).strip()
        if text:
            sections[key] = text

    if not sections["README.md"]:
        sections = _fallback_documentation({}, [], {})

    return sections


def _fallback_documentation(
    requirement_doc: dict, file_list: list, test_report: dict
) -> dict[str, str]:
    title = requirement_doc.get("title", "Generated Website")
    name = requirement_doc.get("project_name", "website")

    features = requirement_doc.get("features", ["Responsive design", "Modern UI"])
    features_str = "\n".join(f"- {f}" for f in features)
    structure_str = "\n".join(file_list[:20]) if file_list else "src/\n  App.jsx\n  main.jsx\n  index.css"

    readme = f"""# {title}

{requirement_doc.get('description', 'A generated website project.')}

## Features

{features_str}

## Tech Stack

- React 18
- Vite
- Tailwind CSS
- React Router

## Quick Start

```bash
npm install
npm run dev
```

Open http://localhost:5173 in your browser.

## Project Structure

```
{structure_str}
```

## Test Status

{'All tests passed' if test_report.get('passed') else 'Some tests failed - see test report'}
"""

    installation = f"""# Installation Guide

## Prerequisites

- Node.js 18+ and npm

## Steps

1. Extract the project ZIP or clone the repository
2. Navigate to the project directory:
   ```bash
   cd {name}
   ```
3. Install dependencies:
   ```bash
   npm install
   ```
4. Start the development server:
   ```bash
   npm run dev
   ```
5. Build for production:
   ```bash
   npm run build
   npm run preview
   ```
"""

    architecture = f"""# Architecture Documentation

## Overview

{title} is a single-page application built with React and Vite.

## Architecture Diagram

```
┌─────────────────────────────────────┐
│           Browser (React)           │
├─────────────────────────────────────┤
│  App.jsx                            │
│  ├── Router (react-router-dom)      │
│  ├── Components/                    │
│  └── Pages/                         │
├─────────────────────────────────────┤
│  Styling: Tailwind CSS              │
│  Build: Vite                        │
└─────────────────────────────────────┘
```

## Component Structure

- **App.jsx** - Root component with routing
- **components/** - Reusable UI components
- **pages/** - Page-level components

## Data Flow

User interactions trigger React state updates, which re-render components.
"""

    return {
        "README.md": readme,
        "INSTALLATION.md": installation,
        "ARCHITECTURE.md": architecture,
    }
