import csv
import os
from typing import Any

from config import EXPORT_DIR


def export_csv(task_id: int, data: list[dict[str, Any]], filename: str = None) -> str:
    if not data:
        return ""
    if not filename:
        filename = f"task_{task_id}.csv"
    filepath = os.path.join(EXPORT_DIR, filename)

    columns = list(data[0].keys())
    with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(data)

    return filepath
