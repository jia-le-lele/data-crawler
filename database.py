import json
import sqlite3
import time
from typing import Any, Optional

from config import DATABASE_PATH


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plugin_name TEXT NOT NULL,
            params TEXT NOT NULL DEFAULT '{}',
            status TEXT NOT NULL DEFAULT 'pending',
            row_count INTEGER NOT NULL DEFAULT 0,
            created_at REAL NOT NULL,
            finished_at REAL
        )
    """)
    conn.commit()
    conn.close()


def create_task(plugin_name: str, params: dict) -> int:
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO tasks (plugin_name, params, status, created_at) VALUES (?, ?, 'running', ?)",
        (plugin_name, json.dumps(params, ensure_ascii=False), time.time()),
    )
    task_id = cur.lastrowid
    conn.commit()
    conn.close()
    return task_id


def finish_task(task_id: int, row_count: int, status: str = "done"):
    conn = get_conn()
    conn.execute(
        "UPDATE tasks SET status=?, row_count=?, finished_at=? WHERE id=?",
        (status, row_count, time.time(), task_id),
    )
    conn.commit()
    conn.close()


def get_tasks(limit: int = 50) -> list[dict]:
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM tasks ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_task(task_id: int) -> Optional[dict]:
    conn = get_conn()
    row = conn.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def save_data(task_id: int, data: list[dict[str, Any]]):
    """将爬取结果存入动态数据表"""
    if not data:
        return
    conn = get_conn()
    table = f"task_data_{task_id}"
    columns = list(data[0].keys())

    col_defs = ", ".join(f'"{c}" TEXT' for c in columns)
    conn.execute(f'CREATE TABLE IF NOT EXISTS "{table}" ({col_defs})')

    placeholders = ", ".join("?" for _ in columns)
    col_names = ", ".join(f'"{c}"' for c in columns)
    for row in data:
        values = [str(row.get(c, "")) for c in columns]
        conn.execute(f'INSERT INTO "{table}" ({col_names}) VALUES ({placeholders})', values)

    conn.commit()
    conn.close()


def get_data(task_id: int) -> list[dict]:
    conn = get_conn()
    table = f"task_data_{task_id}"
    try:
        rows = conn.execute(f'SELECT * FROM "{table}"').fetchall()
        columns = [desc[0] for desc in conn.execute(f'SELECT * FROM "{table}" LIMIT 1').description]
        conn.close()
        return [dict(zip(columns, row)) for row in rows]
    except sqlite3.OperationalError:
        conn.close()
        return []


# 初始化
init_db()
