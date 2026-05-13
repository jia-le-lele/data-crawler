import asyncio
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

import database as db
from models import CrawlRequest
from plugins import get_all_plugins, get_plugin
from exporters.csv_exporter import export_csv
from exporters.json_exporter import export_json


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    # 预加载插件
    get_all_plugins()
    yield


app = FastAPI(title="DataCrawler", version="1.0.0", lifespan=lifespan)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")

INDEX_HTML = os.path.join(BASE_DIR, "templates", "index.html")


@app.get("/")
async def index():
    return FileResponse(INDEX_HTML)


# ========== API ==========

@app.get("/api/plugins")
async def api_plugins():
    plugins = get_all_plugins()
    return [p.to_dict() for p in plugins.values()]


@app.post("/api/crawl")
async def api_crawl(req: CrawlRequest):
    plugin = get_plugin(req.plugin_name)
    if not plugin:
        return {"error": f"插件 '{req.plugin_name}' 不存在"}

    task_id = db.create_task(req.plugin_name, req.params)

    # 异步执行采集
    asyncio.create_task(_run_crawl(task_id, plugin, req.params))

    return {"task_id": task_id, "status": "running"}


async def _run_crawl(task_id: int, plugin, params: dict):
    try:
        loop = asyncio.get_event_loop()
        data = await loop.run_in_executor(None, lambda: plugin.crawl(**params))
        db.save_data(task_id, data)
        db.finish_task(task_id, len(data), "done")
    except Exception as e:
        db.finish_task(task_id, 0, "error")


@app.get("/api/tasks")
async def api_tasks():
    return db.get_tasks()


@app.get("/api/tasks/{task_id}")
async def api_task_detail(task_id: int):
    task = db.get_task(task_id)
    if not task:
        return {"error": "任务不存在"}
    task["data"] = db.get_data(task_id)
    return task


@app.get("/api/export/{task_id}")
async def api_export(task_id: int, format: str = Query(default="csv")):
    data = db.get_data(task_id)
    if not data:
        return {"error": "无数据可导出"}

    if format == "json":
        filepath = export_json(task_id, data)
    elif format == "csv":
        filepath = export_csv(task_id, data)
    else:
        return {"error": f"不支持的格式: {format}"}

    return FileResponse(filepath, filename=os.path.basename(filepath))


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("app:app", host="0.0.0.0", port=port)
