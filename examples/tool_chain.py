"""Tool chaining — pipe the output of one tool into another."""

import asyncio

from superagent_toolkit import (
    JSONParseTool,
    ResultCache,
    ToolRegistry,
    WebFetchTool,
)


async def main() -> None:
    # Set up registry and cache
    registry = ToolRegistry()
    registry.register(WebFetchTool())
    registry.register(JSONParseTool())

    cache = ResultCache(default_ttl=120)

    # --- Chain: fetch a JSON API, then parse a value from the response ---

    print("Step 1: Fetching JSON from a public API...")
    fetch_tool = registry.get("web_fetch")
    fetch_result = await cache.get_or_execute(
        fetch_tool,
        url="https://httpbin.org/json",
    )
    print(f"  Status: {fetch_result['status_code']}")

    print("\nStep 2: Parsing the response body...")
    json_tool = registry.get("json_parse")
    parse_result = await json_tool.execute(
        text=fetch_result["text"],
        path="slideshow.title",
    )
    print(f"  Extracted title: {parse_result['value']}")

    # --- Demonstrate caching ---
    print("\nStep 3: Fetching same URL again (should use cache)...")
    fetch_result_2 = await cache.get_or_execute(
        fetch_tool,
        url="https://httpbin.org/json",
    )
    print(f"  Cache size: {cache.size}")
    print(f"  Same result: {fetch_result_2['status_code'] == fetch_result['status_code']}")

    print("\nDone! Tool chain completed successfully.")


if __name__ == "__main__":
    asyncio.run(main())
