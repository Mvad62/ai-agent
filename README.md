# AI Agent (Python + OpenAI-compatible API)

Универсальный AI-агент с инструментами: интернет-поиск, погода, криптовалюты,
fiat-валюты, файлы, QR-коды. История диалога сохраняется в `memory.json`.

## Инструменты

| Инструмент          | Что делает                              | Источник данных        |
|---------------------|------------------------------------------|-----------------------|
| `web_search`        | Поиск в интернете                        | DuckDuckGo (ddgs)     |
| `get_weather`       | Погода + прогноз для любого города       | Open-Meteo (без ключа)|
| `get_crypto_price`  | Курс BTC/ETH/SOL и др.                   | CoinGecko (без ключа) |
| `get_forex_rate`    | Курсы EUR/USD/RUB и др., конвертация     | open.er-api.com       |
| `read_file` / `write_file` / `list_files` | Работа с файлами в песочнице `user_files/` | локально |
| `generate_qr_code`  | QR-код (PNG в `output/` + превью в консоли) | qrcode (локально)  |

## Установка

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/macOS
pip install -r requirements.txt
```

## Настройка (.env)

```bash
copy .env.example .env        # Windows
```

Заполните:

- `OPENAI_API_KEY` — ключ API
- `OPENAI_BASE_URL` — необязательно, для других провайдеров:
  - OpenRouter: `https://openrouter.ai/api/v1`
  - Groq: `https://api.groq.com/openai/v1`
  - Ollama (локальные модели): `http://localhost:11434/v1`
- `MODEL_NAME` — модель, по умолчанию `gpt-4o-mini`

Агент работает с **любым OpenAI-совместимым API** — достаточно поменять
`OPENAI_BASE_URL` и `MODEL_NAME`.

## Запуск

```bash
python main.py
```

Примеры запросов:

- `Погода в Казани на 3 дня`
- `Курс биткоина и эфира в рублях`
- `Сколько будет 250 евро в долларах?`
- `Найди в интернете, что такое RAG в LLM`
- `Сохрани список покупок в файл shopping.txt: молоко, хлеб`
- `Прочитай shopping.txt`
- `Сделай QR-код для ссылки https://example.com`

Команды в чате: `/reset` — очистить память, `/exit` — выход.

## Структура

```
main.py            — CLI-чат
agent/
  core.py          — цикл agent loop (tool calling)
  memory.py        — история диалога в memory.json
  tools/
    __init__.py    — схемы инструментов + диспетчер
    web_search.py  — DuckDuckGo
    weather.py     — Open-Meteo
    crypto.py      — CoinGecko
    forex.py       — курсы fiat-валют
    file_tools.py  — чтение/запись файлов (песочница user_files/)
    qr_code.py     — генерация QR-кодов
memory.json        — persists history (создаётся автоматически)
```

## Безопасность

- Файловые инструменты ограничены папкой `user_files/` (защита от `../`).
- Ключ API хранится только в `.env` (файл в `.gitignore`).
- Результат инструмента обрезается до 15 000 символов, история — до 100 сообщений.
