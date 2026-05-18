import os
import re
import json
from typing import Any, Dict, List, Optional

from openai import OpenAI

from .memory import Memory
from .tools import ToolRegistry
from .prompts import SYSTEM_PROMPT


class Agent:
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "moonshot-v1-8k",
        memory: Optional[Memory] = None,
        tools: Optional[ToolRegistry] = None,
        max_iterations: int = 10,
    ):
        self.client = OpenAI(
            base_url="https://api.moonshot.cn/v1",
            api_key=api_key or os.environ.get("MOONSHOT_API_KEY"),
        )
        self.model = model
        self.memory = memory or Memory()
        self.tools = tools
        self.max_iterations = max_iterations

    def _build_system_prompt(self) -> str:
        prompt = SYSTEM_PROMPT
        if self.tools:
            tool_descriptions = json.dumps(self.tools.list_tools(), indent=2, ensure_ascii=False)
            prompt += f"\n\nAvailable tools:\n{tool_descriptions}"
        return prompt

    def _call_llm(self) -> str:
        messages = self.memory.get_messages()
        # Ensure system prompt is present as the first message
        system_content = self._build_system_prompt()
        if not messages or messages[0].get("role") != "system":
            messages.insert(0, {"role": "system", "content": system_content})
        else:
            messages[0]["content"] = system_content

        # OpenAI-compatible APIs expect system inside the messages list
        chat_messages = [
            {"role": m["role"], "content": m["content"]}
            for m in messages
            if m["role"] in ("system", "user", "assistant")
        ]

        response = self.client.chat.completions.create(
            model=self.model,
            max_tokens=4096,
            messages=chat_messages,
        )
        return response.choices[0].message.content

    def _parse_response(self, text: str) -> Dict[str, Any]:
        result = {"thought": None, "action": None, "action_input": None, "final_answer": None}

        thought_match = re.search(r"Thought:\s*(.*?)(?=\n(?:Action|Final Answer):|$)", text, re.DOTALL | re.IGNORECASE)
        if thought_match:
            result["thought"] = thought_match.group(1).strip()

        action_match = re.search(r"Action:\s*(\w+?)(?=\nAction Input:|$)", text, re.DOTALL | re.IGNORECASE)
        if action_match:
            result["action"] = action_match.group(1).strip()

        action_input_match = re.search(r"Action Input:\s*(.*?)(?=\n(?:Thought|Action|Final Answer):|$)", text, re.DOTALL | re.IGNORECASE)
        if action_input_match:
            raw_input = action_input_match.group(1).strip()
            try:
                result["action_input"] = json.loads(raw_input)
            except json.JSONDecodeError:
                result["action_input"] = raw_input

        final_match = re.search(r"Final Answer:\s*(.*)", text, re.DOTALL | re.IGNORECASE)
        if final_match:
            result["final_answer"] = final_match.group(1).strip()

        return result

    def run(self, task: str) -> str:
        # Initialize memory with system prompt handled inside _call_llm
        self.memory.clear()
        self.memory.add("user", f"Task: {task}")

        for i in range(self.max_iterations):
            response_text = self._call_llm()
            self.memory.add("assistant", response_text)

            parsed = self._parse_response(response_text)

            if parsed["final_answer"] is not None:
                return parsed["final_answer"]

            if parsed["action"] is not None:
                if self.tools is None:
                    obs = "Error: No tools available."
                else:
                    obs = self.tools.execute(
                        parsed["action"],
                        parsed["action_input"] or {},
                    )
                observation_text = f"Observation: {obs}"
                self.memory.add("user", observation_text)
            else:
                # No action and no final answer: ask the model to clarify
                self.memory.add("user", "Please provide either a Thought + Action or a Final Answer.")

        return "Reached maximum iterations without a final answer."
