"""Курсы fiat-валют (EUR/USD/RUB и др.) через open.er-api.com (бесплатно, без ключа)."""
import requests


def get_forex_rate(base: str, target: str, amount: float = 1) -> str:
    base = base.strip().upper()
    target = target.strip().upper()
    if base == target:
        return f"1 {base} = 1 {base}"

    try:
        resp = requests.get(f"https://open.er-api.com/v6/latest/{base}", timeout=10)
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as e:
        return f"Ошибка запроса курсов валют: {e}"

    if data.get("result") != "success":
        return f"Валюта «{base}» не поддерживается"

    rates = data.get("rates", {})
    if target not in rates:
        return f"Валюта «{target}» не поддерживается. Доступно, например: USD, EUR, RUB, GBP, CNY, KZT, UAH"

    rate = rates[target]
    result = float(amount) * rate
    return (
        f"Курс {base}/{target}: 1 {base} = {rate:,.4f} {target}".replace(",", " ") + "\n"
        f"{amount:g} {base} = {result:,.2f} {target}".replace(",", " ")
        + f"\nОбновлено: {data.get('time_last_update_utc', 'н/д')}"
    )
