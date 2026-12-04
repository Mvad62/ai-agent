"""Ядро агента: цикл Chat Completions с автоматическим вызовом инструментов."""
import json

from openai import OpenAI

from .memory import ConversationMemory
from .tools import TOOL_SCHEMAS, execute_tool

SYSTEM_PROMPT = (
    "Ты — полезный AI-ассистент с инструментами. Отвечай на языке пользователя.\n"
    "Доступные инструменты: поиск в DuckDuckGo, погода (Open-Meteo), курсы криптовалют "
    "(CoinGecko), курсы fiat-валют, работа с файлами (чтение/запись в user_files/), "
    "генерация QR-кодов.\n"
    "Если вопрос требует актуальных данных (погода, курсы, новости) — всегда используй "
    "инструменты, не выдумывай факты. После получения результатов дай короткий, "
    "понятный ответ с числами и фактами."
)

MAX_TOOL_ROUNDS = 8  # защита от бесконечного цикла вызовов


class Agent:
    def __init__(self, model: str, api_key: str, base_url: str | None = None):
        self.model = model
        self.client = OpenAI(api_key=api_key, base_url=base_url or None)
        self.memory = ConversationMemory()

    def _request(self):
        """Один запрос к модели с историей и схемами инструментов."""
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + self.memory.as_messages()
        return self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=TOOL_SCHEMAS,
            temperature=0.3,
        )

    def chat(self, user_text: str, on_tool=None) -> str:
        """Обработать реплику пользователя; вернуть финальный ответ текста.

        on_tool(name, args) — колбэк для отображения вызова инструмента в CLI.
        """
        self.memory.add("user", user_text)

        for _ in range(MAX_TOOL_ROUNDS):
            response = self._request()
            msg = response.choices[0].message

            if not msg.tool_calls:
                answer = msg.content or ""
                self.memory.add("assistant", answer)
                self.memory.save()
                return answer

            # Сохраняем сообщение с вызовами инструментов
            self.memory.add(
                "assistant",
                msg.content,
                tool_calls=[
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments,
                        },
                    }
                    for tc in msg.tool_calls
                ],
            )

            for tc in msg.tool_calls:
                try:
                    args = json.loads(tc.function.arguments or "{}")
                except json.JSONDecodeError:
                    args = {}
                if on_tool:
                    on_tool(tc.function.name, args)
                result = execute_tool(tc.function.name, args)
                self.memory.add(
                    "tool",
                    result[:15000],  # не раздувать контекст
                    tool_call_id=tc.id,
                    name=tc.function.name,
                )

        answer = "Слишком много попыток вызова инструментов — остановился. Уточни запрос."
        self.memory.add("assistant", answer)
        self.memory.save()
        return answer

    def reset(self):
        self.memory.clear()
