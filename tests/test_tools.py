"""Смоук-тест инструментов без обращения к LLM. Запуск: python tests/test_tools.py"""
import sys

if sys.stdout.encoding and sys.stdout.encoding.lower().replace("-", "") != "utf8":
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))

from agent.tools import execute_tool
from agent.memory import ConversationMemory


def t(title, fn):
    print(f"--- {title} ---")
    try:
        print(fn()[:400])
    except Exception as e:
        print(f"FAIL: {e}")
    print()


t("weather", lambda: execute_tool("get_weather", {"city": "Казань", "days": 2}))
t("crypto", lambda: execute_tool("get_crypto_price", {"coins": "BTC,ETH", "currency": "rub"}))
t("forex", lambda: execute_tool("get_forex_rate", {"base": "EUR", "target": "USD", "amount": 250}))
t("file write", lambda: execute_tool("write_file", {"path": "test.txt", "content": "привет от агента"}))
t("file read", lambda: execute_tool("read_file", {"path": "test.txt"}))
t("file sandbox", lambda: execute_tool("read_file", {"path": "../secret.txt"}))
t("file list", lambda: execute_tool("list_files", {}))
t("qr", lambda: execute_tool("generate_qr_code", {"data": "https://example.com", "filename": "demo"})[:250])
t("search", lambda: execute_tool("web_search", {"query": "Python 3.13 new features", "max_results": 2}))


def memory_check():
    from pathlib import Path
    m = ConversationMemory(path=Path(__file__).parent / "_tmp_memory.json")
    m.add("user", "привет")
    m.add("assistant", "здравствуй")
    m.save()
    m2 = ConversationMemory(path=Path(__file__).parent / "_tmp_memory.json")
    ok = len(m2.messages) == 2 and m2.messages[0]["content"] == "привет"
    (Path(__file__).parent / "_tmp_memory.json").unlink()
    return f"memory.json round-trip: {'OK' if ok else 'FAIL'}"


print(t("memory", memory_check))
