"""Поиск в интернете через DuckDuckGo (библиотека ddgs)."""


def web_search(query: str, max_results: int = 5) -> str:
    try:
        from ddgs import DDGS
    except ImportError:
        return "Ошибка: пакет ddgs не установлен (pip install ddgs)"

    max_results = max(1, min(int(max_results), 10))
    results = []
    last_error = None
    # Перебираем бэкенды: дефолтный, затем html/lite — на случай rate-limit
    for backend in (None, "html", "lite"):
        try:
            kwargs = {"max_results": max_results}
            if backend:
                kwargs["backend"] = backend
            with DDGS() as ddgs:
                results = list(ddgs.text(query, **kwargs))
            if results:
                break
        except Exception as e:
            last_error = e
    if not results:
        return f"По запросу «{query}» ничего не найдено." + (f" ({last_error})" if last_error else "")

    lines = [f"Результаты поиска по запросу «{query}»:"]
    for i, r in enumerate(results, 1):
        title = r.get("title") or "без названия"
        url = r.get("href") or r.get("url") or r.get("link") or ""
        body = (r.get("body") or "").strip()
        if len(body) > 300:
            body = body[:300] + "…"
        lines.append(f"{i}. {title}\n   {url}\n   {body}")
    return "\n".join(lines)
