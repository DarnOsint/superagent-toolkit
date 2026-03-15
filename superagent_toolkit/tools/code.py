"""Code execution tools — run Python scripts and Bash commands."""

from __future__ import annotations

import asyncio
import sys
import tempfile
from pathlib import Path
from typing import Any

from ..base import BaseTool


class PythonExecuteTool(BaseTool):
    """Execute a Python code snippet and capture stdout/stderr."""

    name = "python_execute"
    description = "Execute Python code and return stdout, stderr, and exit code."
    parameters = {
        "code": {
            "type": "string",
            "description": "Python source code to execute",
            "required": True,
        },
        "timeout": {
            "type": "number",
            "description": "Maximum execution time in seconds",
            "required": False,
            "default": 30,
        },
    }

    async def execute(self, **kwargs: Any) -> dict[str, Any]:
        params = self.validate_params(kwargs)
        code: str = params["code"]
        timeout: float = params.get("timeout", 30)

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".py", delete=False
        ) as tmp:
            tmp.write(code)
            tmp_path = tmp.name

        try:
            proc = await asyncio.create_subprocess_exec(
                sys.executable,
                tmp_path,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await asyncio.wait_for(
                proc.communicate(), timeout=timeout
            )
            return {
                "exit_code": proc.returncode,
                "stdout": stdout.decode(errors="replace")[:50_000],
                "stderr": stderr.decode(errors="replace")[:50_000],
            }
        except asyncio.TimeoutError:
            proc.kill()  # type: ignore[union-attr]
            return {
                "exit_code": -1,
                "stdout": "",
                "stderr": f"Execution timed out after {timeout}s",
            }
        finally:
            Path(tmp_path).unlink(missing_ok=True)


class BashTool(BaseTool):
    """Execute a Bash command and capture output."""

    name = "bash"
    description = "Execute a Bash shell command and return stdout, stderr, and exit code."
    parameters = {
        "command": {
            "type": "string",
            "description": "The shell command to run",
            "required": True,
        },
        "timeout": {
            "type": "number",
            "description": "Maximum execution time in seconds",
            "required": False,
            "default": 30,
        },
        "cwd": {
            "type": "string",
            "description": "Working directory for the command",
            "required": False,
            "default": None,
        },
    }

    async def execute(self, **kwargs: Any) -> dict[str, Any]:
        params = self.validate_params(kwargs)
        command: str = params["command"]
        timeout: float = params.get("timeout", 30)
        cwd: str | None = params.get("cwd")

        try:
            proc = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=cwd,
            )
            stdout, stderr = await asyncio.wait_for(
                proc.communicate(), timeout=timeout
            )
            return {
                "exit_code": proc.returncode,
                "stdout": stdout.decode(errors="replace")[:50_000],
                "stderr": stderr.decode(errors="replace")[:50_000],
            }
        except asyncio.TimeoutError:
            proc.kill()  # type: ignore[union-attr]
            return {
                "exit_code": -1,
                "stdout": "",
                "stderr": f"Command timed out after {timeout}s",
            }
