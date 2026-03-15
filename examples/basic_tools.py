"""Basic usage — register tools, list them, and execute one."""

import asyncio

from superagent_toolkit import (
    FileListTool,
    JSONParseTool,
    PythonExecuteTool,
    ToolRegistry,
    WebFetchTool,
)


async def main() -> None:
    # 1. Create a registry and register some tools
    registry = ToolRegistry()
    registry.register(WebFetchTool())
    registry.register(PythonExecuteTool())
    registry.register(JSONParseTool())
    registry.register(FileListTool())

    # 2. List all registered tools
    print("Registered tools:")
    for tool in registry.list_tools():
        print(f"  - {tool.name}: {tool.description}")

    # 3. Print tool schemas (for LLM function calling)
    print("\nTool schemas:")
    for schema in registry.get_schema():
        print(f"  {schema['name']}: {len(schema['parameters'].get('properties', {}))} params")

    # 4. Execute the Python tool
    python_tool = registry.get("python_execute")
    result = await python_tool.execute(code="print('Hello from Superagent Toolkit!')")
    print(f"\nPython execution result:\n  stdout: {result['stdout'].strip()}")
    print(f"  exit_code: {result['exit_code']}")

    # 5. Parse some JSON
    json_tool = registry.get("json_parse")
    result = await json_tool.execute(
        text='{"users": [{"name": "Alice"}, {"name": "Bob"}]}',
        path="users.1.name",
    )
    print(f"\nJSON parse result: {result['value']}")

    # 6. List files in the current directory
    file_list_tool = registry.get("file_list")
    result = await file_list_tool.execute(path=".")
    print(f"\nFiles in current directory: {result['count']} items")


if __name__ == "__main__":
    asyncio.run(main())
