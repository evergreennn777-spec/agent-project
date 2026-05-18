from typing import List, Dict, Any


class Memory:
    def __init__(self, max_messages: int = 20):
        self.max_messages = max_messages
        self.messages: List[Dict[str, Any]] = []

    def add(self, role: str, content: str):
        self.messages.append({"role": role, "content": content})
        if len(self.messages) > self.max_messages:
            # Keep system message if present, otherwise trim oldest
            if self.messages and self.messages[0].get("role") == "system":
                self.messages = [self.messages[0]] + self.messages[-(self.max_messages - 1):]
            else:
                self.messages = self.messages[-self.max_messages:]

    def get_messages(self) -> List[Dict[str, Any]]:
        return self.messages.copy()

    def clear(self):
        system = None
        if self.messages and self.messages[0].get("role") == "system":
            system = self.messages[0]
        self.messages = [system] if system else []
