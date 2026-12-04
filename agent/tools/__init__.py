"""Реестр инструментов агента: схемы для OpenAI Function Calling + диспетчер вызовов."""
from . import web_search, weather, crypto, file_tools, forex, qr_code

# name -> callable(**kwargs) -> str
TOOL_FUNCTIONS = {
    "web_search": web_search.web_search,
    "get_weather": weather.get_weather,
    "get_crypto_price": crypto.get_crypto_price,
    "read_file": file_tools.read_file,
    "write_file": file_tools.write_file,
    "list_files": file_tools.list_files,
    "get_forex_rate": forex.get_forex_rate,
    "generate_qr_code": qr_code.generate_qr_code,
}

# Схемы инструментов в формате OpenAI tool-calling
TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "Поиск информации в интернете через DuckDuckGo. Возвращает заголовки, ссылки и краткие описания результатов.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Поисковый запрос"},
                    "max_results": {
                        "type": "integer",
                        "description": "Количество результатов (1-10), по умолчанию 5",
                        "minimum": 1,
                        "maximum": 10,
                    },
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Погода для любого города: текущая температура, ощущаемая, ветер, влажность, прогноз на несколько дней (Open-Meteo).",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "Название города (можно на русском или английском)"},
                    "days": {
                        "type": "integer",
                        "description": "Количество дней прогноза (1-7), 1 = только текущая погода",
                        "minimum": 1,
                        "maximum": 7,
                    },
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_crypto_price",
            "description": "Курс криптовалют (Bitcoin, Ethereum, Tether и др.) в выбранной валюте через CoinGecko.",
            "parameters": {
                "type": "object",
                "properties": {
                    "coins": {
                        "type": "string",
                        "description": "Символы или названия монет через запятую, например: BTC, ETH, SOL",
                    },
                    "currency": {
                        "type": "string",
                        "description": "Валюта котировки: usd, eur, rub и т.п. По умолчанию usd",
                    },
                },
                "required": ["coins"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Чтение текстового файла из рабочей папки агента (user_files/).",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Относительный путь к файлу, например notes.txt"},
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Запись текстового файла в рабочую папку агента (user_files/). Перезаписывает существующий файл.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Относительный путь к файлу, например notes.txt"},
                    "content": {"type": "string", "description": "Текст для записи"},
                    "append": {"type": "boolean", "description": "true = дописать в конец файла вместо перезаписи"},
                },
                "required": ["path", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "Список файлов в рабочей папке агента (user_files/).",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_forex_rate",
            "description": "Курсы обычных валют (EUR/USD/RUB и другие) относительно друг друга. Конвертирует сумму или возвращает курс.",
            "parameters": {
                "type": "object",
                "properties": {
                    "base": {"type": "string", "description": "Исходная валюта, например USD"},
                    "target": {"type": "string", "description": "Целевая валюта, например RUB"},
                    "amount": {"type": "number", "description": "Сумма для конвертации. По умолчанию 1"},
                },
                "required": ["base", "target"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "generate_qr_code",
            "description": "Генерация QR-кода из текста/ссылки. Сохраняет PNG-файл в папку output/ и возвращает путь к нему.",
            "parameters": {
                "type": "object",
                "properties": {
                    "data": {"type": "string", "description": "Текст или ссылка для кодирования"},
                    "filename": {"type": "string", "description": "Имя файла без расширения (опционально)"},
                },
                "required": ["data"],
            },
        },
    },
]


def execute_tool(name: str, arguments: dict) -> str:
    """Вызвать инструмент по имени, вернуть строковый результат для модели."""
    func = TOOL_FUNCTIONS.get(name)
    if func is None:
        return f"Ошибка: неизвестный инструмент '{name}'"
    try:
        return func(**arguments)
    except TypeError as e:
        return f"Ошибка параметров инструмента '{name}': {e}"
    except Exception as e:
        return f"Ошибка выполнения инструмента '{name}': {e}"
