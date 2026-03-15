"""Base tool class for all Superagent Toolkit tools."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field


class ToolParameter(BaseModel):
    """Schema for a single tool parameter."""

    type: str = "string"
    description: str = ""
    required: bool = False
    default: Any = None


class BaseTool(ABC):
    """Abstract base class for all tools.

    Every tool must define a ``name``, ``description``, and ``parameters`` dict,
    and implement the async ``execute`` method.

    Example::

        class GreetTool(BaseTool):
            name = "greet"
            description = "Greet a user by name"
            parameters = {
                "name": {"type": "string", "description": "The name", "required": True}
            }

            async def execute(self, **kwargs):
                return f"Hello, {kwargs['name']}!"
    """

    name: str = ""
    description: str = ""
    parameters: dict[str, Any] = {}

    @abstractmethod
    async def execute(self, **kwargs: Any) -> Any:
        """Run the tool with the given keyword arguments and return the result."""
        ...

    def get_schema(self) -> dict[str, Any]:
        """Return a JSON-serializable schema describing this tool.

        Compatible with OpenAI / Anthropic function-calling formats.
        """
        properties: dict[str, Any] = {}
        required: list[str] = []

        for param_name, param_info in self.parameters.items():
            prop: dict[str, Any] = {"type": param_info.get("type", "string")}
            if "description" in param_info:
                prop["description"] = param_info["description"]
            if param_info.get("default") is not None:
                prop["default"] = param_info["default"]
            properties[param_name] = prop

            if param_info.get("required", False):
                required.append(param_name)

        schema: dict[str, Any] = {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": properties,
            },
        }
        if required:
            schema["parameters"]["required"] = required

        return schema

    def validate_params(self, kwargs: dict[str, Any]) -> dict[str, Any]:
        """Validate and fill defaults for incoming parameters."""
        validated: dict[str, Any] = {}
        for param_name, param_info in self.parameters.items():
            if param_name in kwargs:
                validated[param_name] = kwargs[param_name]
            elif param_info.get("required", False):
                raise ValueError(f"Missing required parameter: {param_name}")
            elif "default" in param_info:
                validated[param_name] = param_info["default"]
        return validated

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} name={self.name!r}>"
