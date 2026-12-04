"""Генерация QR-кодов (библиотека qrcode), сохранение PNG в output/."""
import re
import time
from pathlib import Path

OUTPUT_DIR = Path(__file__).resolve().parents[2] / "output"


def generate_qr_code(data: str, filename: str = "") -> str:
    try:
        import qrcode
    except ImportError:
        return "Ошибка: пакет qrcode не установлен (pip install qrcode[pil])"

    if not data.strip():
        return "Пустой текст для QR-кода"

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    if not filename:
        slug = re.sub(r"[^\w\-]+", "_", data.strip()[:20], flags=re.UNICODE).strip("_")
        filename = f"qr_{slug or int(time.time())}"
    filename = re.sub(r"\.png$", "", filename.strip(), flags=re.IGNORECASE)
    path = OUTPUT_DIR / f"{filename}.png"

    img = qrcode.make(data)
    img.save(path)

    # Бонус: ASCII-превью прямо в консоли
    ascii_map = {0: " ", 1: "█"}
    modules = img.get_matrix() if hasattr(img, "get_matrix") else img.modules
    preview_rows = []
    for row in modules[::2]:  # каждая вторая строка — компенсация высоты символа
        preview_rows.append("".join(ascii_map[1 if v else 0] + ascii_map[1 if v else 0] for v in row))
    preview = "\n".join(preview_rows)

    return f"QR-код сохранён: {path}\nПредпросмотр:\n{preview}"
