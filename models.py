from __future__ import annotations
from pydantic import BaseModel
from typing import Any, Optional


class CrawlRequest(BaseModel):
    plugin_name: str
    params: dict[str, Any] = {}


class TaskInfo(BaseModel):
    id: int
    plugin_name: str
    params: str
    status: str
    row_count: int = 0
    created_at: str
    finished_at: Optional[str] = None


class ExportRequest(BaseModel):
    task_id: int
    format: str = "csv"  # csv / json / db
