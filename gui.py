import os
from pathlib import Path
from dotenv import load_dotenv
import gradio as gr

from src.agent import Agent
from src.tools import registry
from src.memory import Memory


env_path = Path(__file__).resolve().parent / ".env"
if env_path.exists():
    load_dotenv(dotenv_path=env_path)
else:
    load_dotenv()

api_key = os.environ.get("MOONSHOT_API_KEY")
if not api_key:
    raise ValueError(
        "MOONSHOT_API_KEY not found. "
        "Please create a .env file with your MOONSHOT_API_KEY."
    )


def respond(message: str, history: list):
    """Gradio chat handler. Creates a fresh Agent for each task."""
    agent = Agent(
        api_key=api_key,
        tools=registry,
        memory=Memory(max_messages=30),
    )
    return agent.run(message)


if __name__ == "__main__":
    demo = gr.ChatInterface(
        fn=respond,
        title="Agent Assistant",
        description="基于 Moonshot (Kimi) 的自主 ReAct Agent，支持工具调用。",
        examples=[
            "现在几点了？",
            "3 + 5 等于多少？",
            "搜索一下关于 agent 的知识",
        ],
    )
    demo.launch()
