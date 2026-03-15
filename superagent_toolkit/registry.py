"""Tool registry for discovering and managing tools at runtime."""

from __future__ import annotations

from typing import Any

from .base import BaseTool


class ToolRegistry:
    """Central registry that holds tool instances, supports lookup and schema export.

    Example::

        registry = ToolRegistry()
        registry.register(WebFetchTool())
        tool = registry.get("web_fetch")
        result = await tool.execute(url="https://example.com")
    """

    def __init__(self) -> None:
        self._tools: dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        """Register a tool instance. Raises ValueError on duplicate names."""
        if tool.name in self._tools:
            raise ValueError(
                f"Tool '{tool.name}' is already registered. "
                "Unregister it first or use a different name."
            )
        self._tools[tool.name] = tool

    def unregister(self, name: str) -> None:
        """Remove a tool by name. Raises KeyError if not found."""
        if name not in self._tools:
            raise KeyError(f"Tool '{name}' is not registered.")
        del self._tools[name]

    def get(self, name: str) -> BaseTool:
        """Return a tool by name. Raises KeyError if not found."""
        if name not in self._tools:
            raise KeyError(
                f"Tool '{name}' not found. Available: {list(self._tools.keys())}"
            )
        return self._tools[name]

    def list_tools(self) -> list[BaseTool]:
        """Return all registered tool instances."""
        return list(self._tools.values())

    def get_schema(self, name: str | None = None) -> list[dict[str, Any]]:
        """Return JSON schemas for one or all tools.

        If *name* is given, return a single-element list for that tool.
        Otherwise return schemas for every registered tool.
        """
        if name is not None:
            return [self.get(name).get_schema()]
        return [tool.get_schema() for tool in self._tools.values()]

    def __contains__(self, name: str) -> bool:
        return name in self._tools

    def __len__(self) -> int:
        return len(self._tools)

    def __repr__(self) -> str:
        return f"<ToolRegistry tools={list(self._tools.keys())}>"
