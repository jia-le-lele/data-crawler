from typing import Any

from database import save_data


def export_db(task_id: int, data: list[dict[str, Any]]) -> int:
    """数据已通过 database.save_data 存储，此函数作为确认"""
    save_data(task_id, data)
    return len(data)
