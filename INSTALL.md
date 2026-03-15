# Installation Guide

## Requirements

- Python 3.10 or higher
- pip (Python package manager)

## Quick Install

```bash
git clone https://github.com/DarnOsint/superagent-toolkit.git
cd superagent-toolkit
pip install -r requirements.txt
```

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| httpx | >= 0.27.0 | Async HTTP client for web tools and API calls |
| pydantic | >= 2.0 | Data validation and tool schema generation |

## Development Setup

```bash
# Clone the repository
git clone https://github.com/DarnOsint/superagent-toolkit.git
cd superagent-toolkit

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Verify installation
python -c "from superagent_toolkit import ToolRegistry; print('OK')"
```

## Usage as a Library

Add to your own project:

```bash
pip install httpx "pydantic>=2.0"
```

Then copy or symlink the `superagent_toolkit/` package into your project, or add the repo root to your `PYTHONPATH`.

## Troubleshooting

- **ImportError**: Make sure you are running Python 3.10+ (`python --version`)
- **ModuleNotFoundError for httpx**: Run `pip install httpx`
- **Pydantic v1 conflicts**: This toolkit requires Pydantic v2. Check with `pip show pydantic`.
