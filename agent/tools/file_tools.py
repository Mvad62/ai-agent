"""Работа с файлами: чтение/запись в песочнице user_files/ (защита от выхода за пределы)."""
from pathlib import Path

WORKSPACE_DIR = Path(__file__).resolve().parents[2] / "user_files"
MAX_READ_CHARS = 20000


def _safe_path(path: str) -> Path:
    """Разрешить путь только внутри песочницы, иначе ValueError."""
    WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)
    resolved = (WORKSPACE_DIR / path).resolve()
    if not resolved.is_relative_to(WORKSPACE_DIR):
        raise ValueError(f"Путь «{path}» вне рабочей папки агента — запрещено")
    return resolved


def read_file(path: str) -> str:
    try:
        p = _safe_path(path)
    except ValueError as e:
        return f"Ошибка: {e}"
    if not p.exists():
        return f"Файл не найден: {path}"
    if not p.is_file():
        return f"«{path}» не является файлом"
    try:
        text = p.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return f"Файл «{path}» не является текстовым (кодировка UTF-8 не подошла)"
    if len(text) > MAX_READ_CHARS:
        return text[:MAX_READ_CHARS] + f"\n… (обрезано, всего символов: {len(text)})"
    return text if text.strip() else f"Файл «{path}» пуст"


def write_file(path: str, content: str, append: bool = False) -> str:
    try:
        p = _safe_path(path)
    except ValueError as e:
        return f"Ошибка: {e}"
    p.parent.mkdir(parents=True, exist_ok=True)
    mode = "a" if append else "w"
    with open(p, mode, encoding="utf-8") as f:
        f.write(content)
    action = "Дописано в" if append else "Записано в"
    return f"{action} файл «{path}» ({len(content)} символов)"


def list_files() -> str:
    WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)
    files = sorted(p for p in WORKSPACE_DIR.rglob("*") if p.is_file())
    if not files:
        return "Рабочая папка user_files/ пуста"
    lines = ["Файлы в user_files/:"]
    for p in files:
        rel = p.relative_to(WORKSPACE_DIR)
        lines.append(f"- {rel} ({p.stat().st_size} байт)")
    return "\n".join(lines)
