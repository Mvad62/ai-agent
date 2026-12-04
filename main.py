"""CLI-агент: чат с AI, умеющим искать в интернете, показывать погоду, курсы и т.д.

Запуск:  python main.py
"""
import sys
from pathlib import Path

# Windows-консоль по умолчанию в cp866/cp1251 — переключаем вывод в UTF-8
for stream in (sys.stdout, sys.stderr):
    if stream.encoding and stream.encoding.lower().replace("-", "") != "utf8":
        stream.reconfigure(encoding="utf-8")

from dotenv import load_dotenv

load_dotenv()

import os

from agent import Agent


def show_tool(name: str, args: dict):
    preview = ", ".join(f"{k}={str(v)[:60]}" for k, v in args.items())
    print(f"  ⚙ {name}({preview})")


def main():
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key or api_key.startswith("sk-xxxx"):
        print("Не задан OPENAI_API_KEY. Скопируйте .env.example в .env и укажите ключ.")
        sys.exit(1)

    model = os.getenv("MODEL_NAME", "gpt-4o-mini").strip()
    base_url = os.getenv("OPENAI_BASE_URL", "").strip() or None

    agent = Agent(model=model, api_key=api_key, base_url=base_url)
    history = Path(agent.memory.path)
    restored = len(agent.memory.messages)

    print(f"AI-агент: модель {model}" + (f" (base_url: {base_url})" if base_url else ""))
    if restored:
        print(f"Восстановлена история диалога из {history.name}: {restored} сообщений")
    print("Команды: /reset — очистить память, /exit — выход\n")

    while True:
        try:
            user_text = input("Вы: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nПока!")
            break

        if not user_text:
            continue
        if user_text.lower() in ("/exit", "/quit"):
            print("Пока!")
            break
        if user_text.lower() == "/reset":
            agent.reset()
            print("Память очищена.")
            continue

        try:
            answer = agent.chat(user_text, on_tool=show_tool)
        except Exception as e:
            print(f"Ошибка обращения к API: {e}\nПопробуйте ещё раз.")
            continue

        print(f"\nАгент: {answer}\n")


if __name__ == "__main__":
    main()
