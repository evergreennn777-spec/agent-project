import os
from pathlib import Path
from dotenv import load_dotenv

from src.agent import Agent
from src.tools import registry
from src.memory import Memory


def main():
    env_path = Path(__file__).resolve().parent / ".env"
    if env_path.exists():
        load_dotenv(dotenv_path=env_path)
    else:
        load_dotenv()

    api_key = os.environ.get("MOONSHOT_API_KEY")
    if not api_key:
        print("Error: MOONSHOT_API_KEY not found.")
        print(f"Please create a .env file at {env_path} with your key.")
        return

    agent = Agent(
        api_key=api_key,
        tools=registry,
        memory=Memory(max_messages=30),
    )

    print("Autonomous Agent ready. Type a task or 'quit' to exit.\n")
    while True:
        try:
            task = input("Task: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break

        if task.lower() in ("quit", "exit", "q"):
            break
        if not task:
            continue

        print("\nThinking...\n")
        answer = agent.run(task)
        print(f"Result: {answer}\n")


if __name__ == "__main__":
    main()
