# Agent Project

An autonomous ReAct-style agent built with Python and the Moonshot (Kimi) OpenAI-compatible API.

## Features

- **ReAct Loop**: Reasoning + Acting cycle for autonomous task execution
- **Tool System**: Extensible tool registry with decorators
- **Memory Management**: Sliding-window conversation memory
- **Multi-turn Execution**: Agent iterates until it reaches a final answer
- **GUI Support**: Gradio-based chat interface

## Quick Start

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   # or
   pip install openai python-dotenv
   ```

2. Set your Moonshot (Kimi) API key:
   ```bash
   cp .env.example .env
   # edit .env and add your MOONSHOT_API_KEY
   ```

3. Run the agent (CLI):
   ```bash
   python main.py
   ```

   Or launch the GUI:
   ```bash
   pip install gradio
   python gui.py
   ```

## Project Structure

```
agent_project/
├── src/
│   ├── __init__.py
│   ├── agent.py      # Core Agent class with ReAct loop
│   ├── tools.py      # Tool registry and example tools
│   ├── memory.py     # Conversation memory
│   └── prompts.py    # System prompts
├── main.py           # CLI entry point
├── gui.py            # Gradio GUI entry point
├── pyproject.toml    # Project dependencies
└── .env.example      # Environment variable template
```

## Adding Custom Tools

Register a new tool in `src/tools.py` (or any file that imports `registry`):

```python
from src.tools import registry

@registry.register(description="Describe what this tool does.")
def my_tool(param: str) -> str:
    return f"Result: {param}"
```

The agent will automatically discover and use it.

## How It Works

1. You provide a **task**.
2. The agent enters a loop:
   - **Thought**: Analyzes the task and plans next steps.
   - **Action**: Calls a tool if needed.
   - **Observation**: Receives the tool result.
3. When ready, the agent outputs a **Final Answer**.
