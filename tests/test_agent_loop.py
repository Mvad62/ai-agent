"""Мок-тест agent loop: проверяет вызов инструмента и возврат результата в историю без реального API."""
import json
import sys
import types
from pathlib import Path

if sys.stdout.encoding and sys.stdout.encoding.lower().replace("-", "") != "utf8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import agent.core as core

calls = []


class FakeTC:
    id = "c1"
    function = types.SimpleNamespace(
        name="get_weather", arguments=json.dumps({"city": "Москва"})
    )


def fake_create(**kw):
    calls.append(kw)
    if len(calls) == 1:
        assert "tools" in kw and len(kw["tools"]) == 8, "tools schemas missing"
        msg = types.SimpleNamespace(content=None, tool_calls=[FakeTC()])
    else:
        assert any(m["role"] == "tool" for m in kw["messages"]), "tool result missing in history"
        tool_msg = next(m for m in kw["messages"] if m["role"] == "tool")
        assert "Погода" in tool_msg["content"], f"unexpected tool output: {tool_msg['content'][:80]}"
        msg = types.SimpleNamespace(content="В Москве сейчас около 0°C", tool_calls=None)
    return types.SimpleNamespace(choices=[types.SimpleNamespace(message=msg)])


a = core.Agent.__new__(core.Agent)
a.model = "mock"
a.memory = core.ConversationMemory(path=Path("_mock_memory.json"))
a.client = types.SimpleNamespace(
    chat=types.SimpleNamespace(
        completions=types.SimpleNamespace(create=fake_create)
    )
)
ans = a.chat("Погода в Москве?")
print("ANSWER:", ans)
print("roles:", [m["role"] for m in a.memory.messages])
assert Path("_mock_memory.json").exists(), "memory.json not saved"
Path("_mock_memory.json").unlink()
print("MOCK AGENT LOOP OK")
