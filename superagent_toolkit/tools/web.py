"""Web browsing tools — fetch pages and search the web."""

from __future__ import annotations

from typing import Any

import httpx

from ..base import BaseTool


class WebFetchTool(BaseTool):
    """Fetch the contents of a web page by URL."""

    name = "web_fetch"
    description = "Fetch the contents of a web page and return the response text."
    parameters = {
        "url": {
            "type": "string",
            "description": "The URL to fetch",
            "required": True,
        },
        "headers": {
            "type": "object",
            "description": "Optional HTTP headers to include",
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
        headers: dict = params.get("headers", {})
        timeout: float = params.get("timeout", 30)

        async with httpx.AsyncClient(follow_redirects=True) as client:
            response = await client.get(url, headers=headers, timeout=timeout)
            return {
                "status_code": response.status_code,
                "url": str(response.url),
                "content_type": response.headers.get("content-type", ""),
                "text": response.text[:50_000],  # cap to avoid memory issues
            }


class WebSearchTool(BaseTool):
    """Search the web using a search engine API.

    By default this performs a simple GET request to a configurable search
    endpoint.  Override ``search_url`` for your preferred provider.
    """

    name = "web_search"
    description = "Search the web and return results."
    parameters = {
        "query": {
            "type": "string",
            "description": "The search query",
            "required": True,
        },
        "num_results": {
            "type": "integer",
            "description": "Number of results to return",
            "required": False,
            "default": 5,
        },
    }

    search_url: str = "https://html.duckduckgo.com/html/"

    async def execute(self, **kwargs: Any) -> dict[str, Any]:
        params = self.validate_params(kwargs)
        query: str = params["query"]
        num_results: int = params.get("num_results", 5)

        async with httpx.AsyncClient(follow_redirects=True) as client:
            response = await client.post(
                self.search_url,
                data={"q": query},
                headers={"User-Agent": "SuperagentToolkit/1.0"},
                timeout=30,
            )
            return {
                "query": query,
                "status_code": response.status_code,
                "num_results_requested": num_results,
                "raw_html_length": len(response.text),
                "text": response.text[:50_000],
            }
