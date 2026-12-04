"""Погода для любого города через Open-Meteo (бесплатно, без API-ключа)."""
import requests

WMO_CODES = {
    0: "ясно", 1: "преимущественно ясно", 2: "переменная облачность", 3: "пасмурно",
    45: "туман", 48: "изморозь",
    51: "лёгкая морось", 53: "морось", 55: "сильная морось",
    61: "слабый дождь", 63: "дождь", 65: "сильный дождь",
    66: "лёдяной дождь", 67: "сильный ледяной дождь",
    71: "слабый снег", 73: "снег", 75: "сильный снег", 77: "снежная крупа",
    80: "слабый ливень", 81: "ливень", 82: "сильный ливень",
    85: "снежный ливень", 86: "сильный снежный ливень",
    95: "гроза", 96: "гроза с градом", 99: "гроза с сильным градом",
}

def _geocode(city: str) -> dict | None:
    resp = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1, "language": "ru", "format": "json"},
        timeout=10,
    )
    resp.raise_for_status()
    items = resp.json().get("results") or []
    return items[0] if items else None


def get_weather(city: str, days: int = 1) -> str:
    days = max(1, min(int(days), 7))
    try:
        loc = _geocode(city)
        if not loc:
            return f"Город «{city}» не найден."

        resp = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": loc["latitude"],
                "longitude": loc["longitude"],
                "current": "temperature_2m,apparent_temperature,relative_humidity_2m,wind_speed_10m,weather_code",
                "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
                "timezone": "auto",
                "forecast_days": days,
            },
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as e:
        return f"Ошибка запроса погоды: {e}"

    name = ", ".join(filter(None, [loc.get("name"), loc.get("admin1")]))
    cur = data.get("current", {})
    lines = [
        f"Погода: {name}",
        f"Сейчас: {cur.get('temperature_2m')}°C (ощущается как {cur.get('apparent_temperature')}°C), "
        f"{WMO_CODES.get(cur.get('weather_code'), 'код ' + str(cur.get('weather_code')))}, "
        f"влажность {cur.get('relative_humidity_2m')}%, ветер {cur.get('wind_speed_10m')} км/ч",
    ]

    daily = data.get("daily", {})
    dates = daily.get("time", [])
    for i, date in enumerate(dates[:days]):
        code = daily["weather_code"][i]
        lines.append(
            f"{date}: {daily['temperature_2m_min'][i]}…{daily['temperature_2m_max'][i]}°C, "
            f"{WMO_CODES.get(code, code)}, "
            f"вероятность осадков {daily['precipitation_probability_max'][i]}%"
        )
    return "\n".join(lines)
