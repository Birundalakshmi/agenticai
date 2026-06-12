import asyncio

import socket

import subprocess

import sys

from pathlib import Path



_preview_processes: dict[str, subprocess.Popen] = {}

_preview_ports: dict[str, int] = {}



PREVIEW_PORT_MIN = 5200

PREVIEW_PORT_MAX = 5299





def _is_port_free(port: int) -> bool:

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:

        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        try:

            sock.bind(("127.0.0.1", port))

            return True

        except OSError:

            return False





def _allocate_port(project_id: str) -> int:

    preferred = PREVIEW_PORT_MIN + (hash(project_id) % (PREVIEW_PORT_MAX - PREVIEW_PORT_MIN))

    for port in list(range(preferred, PREVIEW_PORT_MAX + 1)) + list(

        range(PREVIEW_PORT_MIN, preferred)

    ):

        if _is_port_free(port):

            return port

    return preferred





async def _wait_for_server(port: int, process: subprocess.Popen, timeout: int = 25) -> bool:

    for _ in range(timeout * 2):

        if process.poll() is not None:

            return False

        if not _is_port_free(port):

            return True

        await asyncio.sleep(0.5)

    return not _is_port_free(port)





async def start_preview(project_path: str, project_id: str, port: int | None = None) -> dict:

    """Start Vite dev server for live preview."""

    base = Path(project_path)

    if not base.exists():

        return {"success": False, "url": "", "message": "Project path not found", "port": 0}



    await stop_preview(project_id)



    pkg = base / "package.json"

    if not pkg.exists():

        return {"success": False, "url": "", "message": "Not a valid frontend project", "port": 0}



    preview_port = port or _allocate_port(project_id)



    node_modules = base / "node_modules"

    if not node_modules.exists():

        code, stderr = await _run_npm(["install", "--no-audit"], str(base), 180)

        if code != 0:

            return {

                "success": False,

                "url": "",

                "message": f"npm install failed: {stderr[:400]}",

                "port": 0,

            }



    try:

        dev_cmd = ["npm", "run", "dev", "--", "--port", str(preview_port), "--host", "127.0.0.1"]

        if sys.platform == "win32":

            process = subprocess.Popen(

                subprocess.list2cmdline(dev_cmd),

                cwd=str(base),

                stdout=subprocess.PIPE,

                stderr=subprocess.PIPE,

                shell=True,

                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0,

            )

        else:

            process = subprocess.Popen(

                dev_cmd,

                cwd=str(base),

                stdout=subprocess.PIPE,

                stderr=subprocess.PIPE,

            )

        _preview_processes[project_id] = process

        _preview_ports[project_id] = preview_port



        ready = await _wait_for_server(preview_port, process)

        if not ready:

            stderr = process.stderr.read().decode("utf-8", errors="replace") if process.stderr else ""

            await stop_preview(project_id)

            return {

                "success": False,

                "url": "",

                "message": f"Dev server failed to start: {stderr[:400]}",

                "port": 0,

            }



        return {

            "success": True,

            "url": f"http://127.0.0.1:{preview_port}",

            "message": "Preview server started",

            "port": preview_port,

        }

    except FileNotFoundError:

        return {

            "success": False,

            "url": "",

            "message": "Node.js/npm not found. Install Node.js to enable live preview.",

            "port": 0,

        }

    except Exception as e:

        return {"success": False, "url": "", "message": str(e), "port": 0}





async def _run_npm(args: list[str], cwd: str, timeout: int) -> tuple[int, str]:

    cmd = ["npm", *args]

    try:

        if sys.platform == "win32":

            proc = await asyncio.create_subprocess_shell(

                subprocess.list2cmdline(cmd),

                cwd=cwd,

                stdout=subprocess.PIPE,

                stderr=subprocess.PIPE,

            )

        else:

            proc = await asyncio.create_subprocess_exec(

                *cmd,

                cwd=cwd,

                stdout=subprocess.PIPE,

                stderr=subprocess.PIPE,

            )

        _, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout)

        return proc.returncode or 0, stderr.decode("utf-8", errors="replace")

    except Exception as e:

        return 1, str(e)





async def stop_preview(project_id: str) -> None:

    process = _preview_processes.pop(project_id, None)

    _preview_ports.pop(project_id, None)

    if process and process.poll() is None:

        process.terminate()

        try:

            process.wait(timeout=5)

        except subprocess.TimeoutExpired:

            process.kill()





def get_preview_port(project_id: str) -> int | None:

    return _preview_ports.get(project_id)


