"""Data tools — parse JSON, read CSV, query SQLite databases."""

from __future__ import annotations

import csv
import io
import json
import sqlite3
from pathlib import Path
from typing import Any

from ..base import BaseTool


class JSONParseTool(BaseTool):
    """Parse a JSON string and optionally extract a value by key path."""

    name = "json_parse"
    description = "Parse a JSON string and optionally extract a nested value using dot-notation."
    parameters = {
        "text": {
            "type": "string",
            "description": "The JSON string to parse",
            "required": True,
        },
        "path": {
            "type": "string",
            "description": "Dot-separated key path (e.g. 'data.items.0.name')",
            "required": False,
            "default": None,
        },
    }

    async def execute(self, **kwargs: Any) -> dict[str, Any]:
        params = self.validate_params(kwargs)
        text: str = params["text"]
        path: str | None = params.get("path")

        data = json.loads(text)

        if path:
            current = data
            for key in path.split("."):
                if isinstance(current, list):
                    current = current[int(key)]
                elif isinstance(current, dict):
                    current = current[key]
                else:
                    raise KeyError(f"Cannot traverse into {type(current).__name__} with key '{key}'")
            return {"path": path, "value": current}

        return {"value": data}


class CSVReadTool(BaseTool):
    """Read and parse a CSV file or CSV string."""

    name = "csv_read"
    description = "Read a CSV file or parse a CSV string and return rows as a list of dicts."
    parameters = {
        "path": {
            "type": "string",
            "description": "Path to a CSV file (provide this OR text, not both)",
            "required": False,
            "default": None,
        },
        "text": {
            "type": "string",
            "description": "Raw CSV text to parse (provide this OR path, not both)",
            "required": False,
            "default": None,
        },
        "delimiter": {
            "type": "string",
            "description": "Column delimiter",
            "required": False,
            "default": ",",
        },
        "max_rows": {
            "type": "integer",
            "description": "Maximum number of rows to return",
            "required": False,
            "default": 1000,
        },
    }

    async def execute(self, **kwargs: Any) -> dict[str, Any]:
        params = self.validate_params(kwargs)
        path: str | None = params.get("path")
        text: str | None = params.get("text")
        delimiter: str = params.get("delimiter", ",")
        max_rows: int = params.get("max_rows", 1000)

        if path and text:
            raise ValueError("Provide either 'path' or 'text', not both.")
        if not path and not text:
            raise ValueError("Provide either 'path' or 'text'.")

        if path:
            file_path = Path(path).expanduser().resolve()
            if not file_path.is_file():
                raise FileNotFoundError(f"CSV file not found: {file_path}")
            text = file_path.read_text(encoding="utf-8")

        reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)  # type: ignore[arg-type]
        rows = []
        for i, row in enumerate(reader):
            if i >= max_rows:
                break
            rows.append(dict(row))

        return {
            "columns": reader.fieldnames or [],
            "row_count": len(rows),
            "rows": rows,
        }


class SQLiteQueryTool(BaseTool):
    """Execute a read-only SQL query against a SQLite database file."""

    name = "sqlite_query"
    description = "Run a SQL query against a SQLite database and return the results."
    parameters = {
        "database": {
            "type": "string",
            "description": "Path to the SQLite database file",
            "required": True,
        },
        "query": {
            "type": "string",
            "description": "SQL query to execute",
            "required": True,
        },
        "params": {
            "type": "array",
            "description": "Positional parameters for the query",
            "required": False,
            "default": [],
        },
        "max_rows": {
            "type": "integer",
            "description": "Maximum number of rows to return",
            "required": False,
            "default": 500,
        },
    }

    async def execute(self, **kwargs: Any) -> dict[str, Any]:
        validated = self.validate_params(kwargs)
        database: str = validated["database"]
        query: str = validated["query"]
        query_params: list = validated.get("params", [])
        max_rows: int = validated.get("max_rows", 500)

        db_path = Path(database).expanduser().resolve()
        if not db_path.is_file():
            raise FileNotFoundError(f"Database not found: {db_path}")

        conn = sqlite3.connect(str(db_path))
        conn.row_factory = sqlite3.Row
        try:
            cursor = conn.execute(query, query_params)
            columns = [desc[0] for desc in cursor.description] if cursor.description else []
            rows = [dict(row) for row in cursor.fetchmany(max_rows)]
            return {
                "columns": columns,
                "row_count": len(rows),
                "rows": rows,
            }
        finally:
            conn.close()
