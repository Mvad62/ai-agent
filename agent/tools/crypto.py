"""Курс криптовалют через CoinGecko (бесплатно, без API-ключа)."""
import requests

# Популярные символы -> id в CoinGecko
SYMBOL_ALIASES = {
    "BTC": "bitcoin", "ETH": "ethereum", "USDT": "tether", "BNB": "binancecoin",
    "SOL": "solana", "XRP": "ripple", "ADA": "cardano", "DOGE": "dogecoin",
    "TON": "the-open-network", "TRX": "tron", "MATIC": "matic-network",
    "LTC": "litecoin", "SHIB": "shiba-inu", "AVAX": "avalanche-2",
    "DOT": "polkadot", "BCH": "bitcoin-cash", "LINK": "chainlink",
    "XMR": "monero", "UNI": "uniswap", "ATOM": "cosmos",
}


def _resolve_coin(coin: str) -> str:
    coin = coin.strip()
    if coin.upper() in SYMBOL_ALIASES:
        return SYMBOL_ALIASES[coin.upper()]
    return coin.lower()  # возможно, уже id вроде "bitcoin"


def get_crypto_price(coins: str, currency: str = "usd") -> str:
    ids = ",".join(dict.fromkeys(_resolve_coin(c) for c in coins.split(",") if c.strip()))
    if not ids:
        return "Укажите хотя бы одну монету, например: BTC, ETH"

    currency = currency.strip().lower()
    try:
        resp = requests.get(
            "https://api.coingecko.com/api/v3/simple/price",
            params={
                "ids": ids,
                "vs_currencies": currency,
                "include_24hr_change": "true",
                "include_market_cap": "true",
            },
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as e:
        return f"Ошибка запроса к CoinGecko: {e}"

    if not data:
        return f"Монеты не найдены: {ids}. Попробуйте символы BTC, ETH, SOL или полное название."

    lines = [f"Курс криптовалют (в {currency.upper()}):"]
    for coin_id, info in data.items():
        price = info.get(currency)
        change = info.get(f"{currency}_24h_change")
        cap = info.get(f"{currency}_market_cap")
        line = f"- {coin_id}: {price:,}".replace(",", " ")
        if change is not None:
            line += f" (24ч: {change:+.2f}%)"
        if cap:
            line += f", капитализация {cap:,.0f}".replace(",", " ")
        lines.append(line)
    return "\n".join(lines)
