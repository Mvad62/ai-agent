"""Сохранение истории диалога в memory.json."""
import json
from pathlib import Path

MEMORY_FILE = Path(__file__).resolve().parents[1] / "memory.json"
MAX_MESSAGES = 100  # сколько последних сообщений хранить


class ConversationMemory:
    def __init__(self, path: Path = MEMORY_FILE):
        self.path = path
        self.messages: list[dict] = []
        self.load()

    def load(self):
        if self.path.exists():
            try:
                data = json.loads(self.path.read_text(encoding="utf-8"))
                self.messages = data.get("messages", [])
            except (json.JSONDecodeError, OSError):
                self.messages = []

    def save(self):
        data = {
            "updated_at": __import__("datetime").datetime.now().isoformat(timespec="seconds"),
            "messages": self.messages[-MAX_MESSAGES:],
        }
        self.path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def add(self, role: str, content: str | None = None, **extra):
        msg = {"role": role, "content": content}
        msg.update(extra)
        self.messages.append(msg)
        self.trim()

    def trim(self):
        """Обрезать историю, не разрывая связку tool-вызовов (system + последние N)."""
        if len(self.messages) > MAX_MESSAGES:
            # system-промпт всегда первый — фиксируется в Agent, здесь просто режем хвост
            self.messages = self.messages[-MAX_MESSAGES:]
        # не начинать историю с tool-сообщения без парного assistant
        while self.messages and self.messages[0]["role"] == "tool":
            self.messages.pop(0)

    def as_messages(self) -> list[dict]:
        """История в формате, пригодном для Chat Completions API."""
        out = []
        for m in self.messages:
            msg = {"role": m["role"], "content": m.get("content")}
            if "tool_calls" in m:
                msg["tool_calls"] = m["tool_calls"]
            if "tool_call_id" in m:
                msg["tool_call_id"] = m["tool_call_id"]
            if m["role"] == "assistant" and msg["content"] is None and "tool_calls" not in msg:
                continue
            out.append(msg)
        return out

    def clear(self):
        self.messages = []
        self.save()
