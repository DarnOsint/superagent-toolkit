"""API calling tool — make HTTP requests to any REST endpoint."""

from __future__ import annotations

from typing import Any

import httpx

from ..base import BaseTool


class APICallTool(BaseTool):
    """Make an HTTP request to a REST API endpoint."""

    name = "api_call"
    description = "Make an HTTP request (GET, POST, PUT, PATCH, DELETE) to any URL and return the response."
    parameters = {
        "url": {
            "type": "string",
            "description": "The API endpoint URL",
            "required": True,
        },
        "method": {
            "type": "string",
            "description": "HTTP method (GET, POST, PUT, PATCH, DELETE)",
            "required": False,
            "default": "GET",
        },
        "headers": {
            "type": "object",
            "description": "HTTP headers",
            "required": False,
            "default": {},
        },
        "body": {
            "type": "object",
            "description": "Request body (sent as JSON for POST/PUT/PATCH)",
            "required": False,
            "default": None,
        },
        "params": {
            "type": "object",
            "description": "URL query parameters",
            "required": False,
            "default": {},
        },
        "timeout": {
            "type": "number",
            "description": "Request timeout in seconds",
            "required": False,
            "default": 30,
        },
    }

    async def execute(self, **kwargs: Any) -> dict[str, Any]:
        params = self.validate_params(kwargs)
        url: str = params["url"]
        method: str = params.get("method", "GET").upper()
        headers: dict = params.get("headers") or {}
        body: dict | None = params.get("body")
        query_params: dict = params.get("params") or {}
        timeout: float = params.get("timeout", 30)

        async with httpx.AsyncClient(follow_redirects=True) as client:
            request_kwargs: dict[str, Any] = {
                "method": method,
                "url": url,
                "headers": headers,
                "params": query_params,
                "timeout": timeout,
            }

            if body is not None and method in ("POST", "PUT", "PATCH"):
                request_kwargs["json"] = body

            response = await client.request(**request_kwargs)

            # Try to parse JSON, fall back to text
            try:
                response_body = response.json()
            except Exception:
                response_body = response.text[:50_000]

            return {
                "status_code": response.status_code,
                "url": str(response.url),
                "headers": dict(response.headers),
                "body": response_body,
            }
