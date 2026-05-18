import json
import inspect
from typing import Any, Callable, Dict, List, Optional
from dataclasses import dataclass


@dataclass
class Tool:
    name: str
    description: str
    func: Callable[..., Any]
    parameters: Dict[str, Any]


class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, Tool] = {}

    def register(
        self,
        name: Optional[str] = None,
        description: Optional[str] = None,
    ) -> Callable:
        def decorator(func: Callable) -> Callable:
            tool_name = name or func.__name__
            tool_desc = description or (func.__doc__ or "").strip()
            sig = inspect.signature(func)
            params = {}
            for param_name, param in sig.parameters.items():
                param_info = {"type": "string"}
                if param.default is not inspect.Parameter.empty:
                    param_info["default"] = param.default
                if param.annotation is not inspect.Parameter.empty:
                    param_info["type"] = param.annotation.__name__
                params[param_name] = param_info
            self._tools[tool_name] = Tool(
                name=tool_name,
                description=tool_desc,
                func=func,
                parameters=params,
            )
            return func
        return decorator

    def get(self, name: str) -> Optional[Tool]:
        return self._tools.get(name)

    def list_tools(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": t.name,
                "description": t.description,
                "parameters": t.parameters,
            }
            for t in self._tools.values()
        ]

    def execute(self, name: str, input_data: Dict[str, Any]) -> Any:
        tool = self.get(name)
        if tool is None:
            return f"Error: Tool '{name}' not found."
        try:
            return tool.func(**input_data)
        except Exception as e:
            return f"Error executing tool '{name}': {e}"


# Global registry instance
registry = ToolRegistry()


# Example tools
@registry.register(description="Get the current date and time.")
def get_current_time() -> str:
    from datetime import datetime
    return datetime.now().isoformat()


@registry.register(description="Add two numbers.")
def add(a: float, b: float) -> float:
    return a + b


@registry.register(description="Search a simulated knowledge base for a keyword.")
def search_knowledge(query: str) -> str:
    knowledge = {
        "python": "Python is a high-level programming language.",
        "agent": "An agent is an autonomous entity that perceives and acts.",
        "claude": "Claude is an AI assistant by Anthropic.",
    }
    results = [v for k, v in knowledge.items() if query.lower() in k]
    return "\n".join(results) if results else "No results found."
