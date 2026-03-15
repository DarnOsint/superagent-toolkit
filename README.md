## 💖 Support This Project — Donations Keep It Free!

Built for the developer and AI agent community. If this saved you hours of work, please consider donating:

- **Bitcoin (BTC):** `bc1pzwa89e05x3ym25729tdduc0t77ktpe2xf24mwlw6ryamx3dz6v9q478eul`
- **Solana (SOL):** `DScse4Skd1JpW3sc7RrdMeJdZVkUpXw6X98B28Uv9Gmp`

Every contribution keeps this project free and actively maintained. Thank you! 🙏

---

# Superagent Toolkit

**Give any AI agent superpowers.** A production-ready Python toolkit providing 20+ tools for agent tool use — web browsing, code execution, file management, API calling, database querying, and more.

Whether you're building autonomous agents, LLM-powered assistants, or multi-step AI workflows, Superagent Toolkit delivers the foundational capabilities your agent needs to interact with the real world.

## Key Features

- **Web Browsing Agent Tools** — Fetch web pages and search the web programmatically
- **Code Execution** — Run Python scripts and Bash commands in sandboxed environments
- **File Management** — Read, write, and list files with built-in permission controls
- **API Calling** — Make HTTP requests to any REST API with full method support
- **Database Querying** — Query SQLite databases, parse JSON, and read CSV files
- **Tool Registry** — Discover, register, and manage tools dynamically at runtime
- **Permission System** — Fine-grained access control for dangerous operations
- **Result Caching** — TTL-based caching to avoid redundant tool calls
- **Pydantic Schemas** — Every tool exposes a JSON-serializable schema for LLM function calling
- **Extensible Base Class** — Build your own tools in minutes with `BaseTool`
- **Zero Lock-in** — Framework-agnostic; works with LangChain, CrewAI, AutoGen, or plain Python
- **Lightweight** — Minimal dependencies (httpx, pydantic)
- **20+ Built-in Tools** — Everything you need out of the box

## Installation

```bash
pip install -r requirements.txt
```

Or install directly:

```bash
pip install httpx "pydantic>=2.0"
```

See [INSTALL.md](INSTALL.md) for detailed installation instructions.

## Quick Start

```python
from superagent_toolkit import ToolRegistry, WebFetchTool, PythonExecuteTool

# Create a registry and register tools
registry = ToolRegistry()
registry.register(WebFetchTool())
registry.register(PythonExecuteTool())

# List available tools
for tool in registry.list_tools():
    print(f"{tool.name}: {tool.description}")

# Execute a tool
result = await registry.get("web_fetch").execute(url="https://example.com")
print(result)
```

## Tool Overview

| Category | Tools | Description |
|----------|-------|-------------|
| **Web** | `WebFetchTool`, `WebSearchTool` | Fetch pages, search the web |
| **File** | `FileReadTool`, `FileWriteTool`, `FileListTool` | Read, write, list files |
| **Code** | `PythonExecuteTool`, `BashTool` | Execute Python & Bash |
| **API** | `APICallTool` | Call any REST API |
| **Data** | `JSONParseTool`, `CSVReadTool`, `SQLiteQueryTool` | Parse JSON, CSV, query SQLite |

## Advanced Usage

### Permission Management

```python
from superagent_toolkit import PermissionManager, BashTool

pm = PermissionManager()
pm.allow("bash", restricted=True)  # require confirmation
pm.deny("file_write")              # block file writes entirely

bash = BashTool(permission_manager=pm)
```

### Result Caching

```python
from superagent_toolkit import ResultCache

cache = ResultCache(default_ttl=300)  # 5 minute TTL
result = cache.get_or_execute(tool, **params)
```

### Building Custom Tools

```python
from superagent_toolkit import BaseTool

class MyTool(BaseTool):
    name = "my_tool"
    description = "Does something awesome"
    parameters = {"input": {"type": "string", "required": True}}

    async def execute(self, **kwargs):
        return f"Processed: {kwargs['input']}"
```

## Examples

- [`examples/basic_tools.py`](examples/basic_tools.py) — Register and run individual tools
- [`examples/tool_chain.py`](examples/tool_chain.py) — Chain multiple tools together in a workflow

## License

MIT License. See [LICENSE](LICENSE) for details.
