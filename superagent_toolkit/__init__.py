"""Superagent Toolkit — Give any AI agent superpowers."""

from .base import BaseTool
from .cache import ResultCache
from .permissions import PermissionLevel, PermissionManager
from .registry import ToolRegistry
from .tools import (
    APICallTool,
    BashTool,
    CSVReadTool,
    FileListTool,
    FileReadTool,
    FileWriteTool,
    JSONParseTool,
    PythonExecuteTool,
    SQLiteQueryTool,
    WebFetchTool,
    WebSearchTool,
)

__version__ = "0.1.0"

__all__ = [
    # Core
    "BaseTool",
    "ToolRegistry",
    "PermissionManager",
    "PermissionLevel",
    "ResultCache",
    # Tools
    "APICallTool",
    "BashTool",
    "CSVReadTool",
    "FileListTool",
    "FileReadTool",
    "FileWriteTool",
    "JSONParseTool",
    "PythonExecuteTool",
    "SQLiteQueryTool",
    "WebFetchTool",
    "WebSearchTool",
]
