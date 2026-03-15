"""File management tools — read, write, and list files."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from ..base import BaseTool


class FileReadTool(BaseTool):
    """Read the contents of a file."""

    name = "file_read"
    description = "Read a file and return its contents as text."
    parameters = {
        "path": {
            "type": "string",
            "description": "Absolute or relative path to the file",
            "required": True,
        },
        "encoding": {
            "type": "string",
            "description": "File encoding",
            "required": False,
            "default": "utf-8",
        },
    }

    async def execute(self, **kwargs: Any) -> dict[str, Any]:
        params = self.validate_params(kwargs)
        path = Path(params["path"]).expanduser().resolve()
        encoding: str = params.get("encoding", "utf-8")

        if not path.is_file():
            raise FileNotFoundError(f"File not found: {path}")

        text = path.read_text(encoding=encoding)
        return {
            "path": str(path),
            "size": path.stat().st_size,
            "content": text,
        }


class FileWriteTool(BaseTool):
    """Write content to a file (creates parent directories if needed)."""

    name = "file_write"
    description = "Write text content to a file. Creates the file if it does not exist."
    parameters = {
        "path": {
            "type": "string",
            "description": "Absolute or relative path to the file",
            "required": True,
        },
        "content": {
            "type": "string",
            "description": "The text content to write",
            "required": True,
        },
        "encoding": {
            "type": "string",
            "description": "File encoding",
            "required": False,
            "default": "utf-8",
        },
        "append": {
            "type": "boolean",
            "description": "Append instead of overwriting",
            "required": False,
            "default": False,
        },
    }

    async def execute(self, **kwargs: Any) -> dict[str, Any]:
        params = self.validate_params(kwargs)
        path = Path(params["path"]).expanduser().resolve()
        content: str = params["content"]
        encoding: str = params.get("encoding", "utf-8")
        append: bool = params.get("append", False)

        path.parent.mkdir(parents=True, exist_ok=True)
        mode = "a" if append else "w"
        path.write_text(content, encoding=encoding) if not append else path.open(
            mode, encoding=encoding
        ).write(content)

        return {
            "path": str(path),
            "size": path.stat().st_size,
            "action": "appended" if append else "written",
        }


class FileListTool(BaseTool):
    """List files and directories at a given path."""

    name = "file_list"
    description = "List files and directories in a given directory."
    parameters = {
        "path": {
            "type": "string",
            "description": "Directory path to list",
            "required": True,
        },
        "pattern": {
            "type": "string",
            "description": "Optional glob pattern to filter results",
            "required": False,
            "default": "*",
        },
        "recursive": {
            "type": "boolean",
            "description": "Recurse into subdirectories",
            "required": False,
            "default": False,
        },
    }

    async def execute(self, **kwargs: Any) -> dict[str, Any]:
        params = self.validate_params(kwargs)
        path = Path(params["path"]).expanduser().resolve()
        pattern: str = params.get("pattern", "*")
        recursive: bool = params.get("recursive", False)

        if not path.is_dir():
            raise NotADirectoryError(f"Not a directory: {path}")

        if recursive:
            entries = list(path.rglob(pattern))
        else:
            entries = list(path.glob(pattern))

        items = []
        for entry in sorted(entries)[:500]:  # cap results
            items.append({
                "name": entry.name,
                "path": str(entry),
                "is_dir": entry.is_dir(),
                "size": entry.stat().st_size if entry.is_file() else None,
            })

        return {
            "directory": str(path),
            "count": len(items),
            "items": items,
        }
