import zipfile
from pathlib import Path


def create_project_zip(project_path: str, output_dir: Path | None = None) -> str:
    """Create a ZIP archive of the generated project."""
    base = Path(project_path)
    if not base.exists():
        raise FileNotFoundError(f"Project path not found: {project_path}")

    if output_dir is None:
        output_dir = base.parent
    output_dir.mkdir(parents=True, exist_ok=True)

    zip_name = f"{base.name}.zip"
    zip_path = output_dir / zip_name

    skip_dirs = {"node_modules", ".git", "__pycache__", "dist", ".vite"}
    skip_extensions = {".pyc", ".pyo"}

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for file_path in base.rglob("*"):
            if file_path.is_file():
                if any(part in skip_dirs for part in file_path.parts):
                    continue
                if file_path.suffix.lower() in skip_extensions:
                    continue
                arcname = str(file_path.relative_to(base.parent))
                zf.write(file_path, arcname)

    return str(zip_path)
