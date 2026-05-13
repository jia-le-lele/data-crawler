import json
import os
from typing import Any

from config import EXPORT_DIR


def export_json(task_id: int, data: list[dict[str, Any]], filename: str = None) -> str:
    if not data:
        return ""
    if not filename:
        filename = f"task_{task_id}.json"
    filepath = os.path.join(EXPORT_DIR, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    return filepath
