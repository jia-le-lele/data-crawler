import re
import requests
from bs4 import BeautifulSoup

from config import REQUEST_HEADERS, REQUEST_TIMEOUT
from plugins.base import BasePlugin


class ZhihuHotPlugin(BasePlugin):
    name = "知乎热榜"
    description = "抓取知乎热榜话题和热度（网页解析）"
    author = "DataCrawler"
    version = "1.1"

    fields = [
        {"key": "rank", "label": "排名"},
        {"key": "title", "label": "话题"},
        {"key": "hot", "label": "热度"},
        {"key": "url", "label": "链接"},
    ]

    def get_params(self):
        return [
            {
                "key": "max_count",
                "label": "最大条数",
                "type": "number",
                "default": 30,
                "required": False,
            }
        ]

    def crawl(self, **params):
        max_count = int(params.get("max_count", 30))
        url = "https://www.zhihu.com/hot"
        resp = requests.get(
            url,
            headers={**REQUEST_HEADERS, "Referer": "https://www.zhihu.com/"},
            timeout=REQUEST_TIMEOUT,
        )
        resp.encoding = "utf-8"
        soup = BeautifulSoup(resp.text, "lxml")

        results = []
        items = soup.select(".HotList-list .HotItem")
        if not items:
            # 备选方案：从页面脚本中提取JSON数据
            items = self._extract_from_script(resp.text, max_count)
            return items[:max_count]

        for i, item in enumerate(items[:max_count], 1):
            title_el = item.select_one(".HotItem-content a")
            if not title_el:
                continue
            title = title_el.get_text(strip=True)
            href = title_el.get("href", "")
            if href.startswith("/"):
                href = "https://www.zhihu.com" + href

            hot_el = item.select_one(".HotItem-metrics")
            hot = hot_el.get_text(strip=True) if hot_el else ""

            results.append({
                "rank": str(i),
                "title": title,
                "hot": hot,
                "url": href,
            })

        return results

    def _extract_from_script(self, html: str, max_count: int) -> list[dict]:
        """从页面内嵌JSON数据中提取热榜"""
        results = []
        try:
            pattern = r'"hotList":\s*(\[.*?\])\s*,'
            match = re.search(pattern, html, re.DOTALL)
            if match:
                import json
                data = json.loads(match.group(1))
                for i, item in enumerate(data[:max_count], 1):
                    target = item.get("target", {})
                    title = target.get("title", "")
                    url = f"https://www.zhihu.com/question/{target.get('id', '')}"
                    hot = item.get("detail_text", "")
                    results.append({
                        "rank": str(i),
                        "title": title,
                        "hot": hot,
                        "url": url,
                    })
        except Exception:
            pass
        return results
