import os
import tempfile

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 云部署时用 /tmp，本地用项目目录
_is_cloud = os.environ.get("PORT") is not None
_data_dir = tempfile.gettempdir() if _is_cloud else BASE_DIR

DATABASE_PATH = os.path.join(_data_dir, "data.db")
PLUGINS_DIR = os.path.join(BASE_DIR, "plugins")
EXPORT_DIR = os.path.join(_data_dir, "exports")

REQUEST_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}

REQUEST_TIMEOUT = 15

os.makedirs(EXPORT_DIR, exist_ok=True)
