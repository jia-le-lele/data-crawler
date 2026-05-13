import requests
from bs4 import BeautifulSoup

from config import REQUEST_HEADERS, REQUEST_TIMEOUT
from plugins.base import BasePlugin


class SinaNewsPlugin(BasePlugin):
    name = "新浪新闻"
    description = "抓取新浪新闻首页最新新闻标题、链接和来源"
    author = "DataCrawler"
    version = "1.0"

    fields = [
        {"key": "title", "label": "标题"},
        {"key": "url", "label": "链接"},
        {"key": "source", "label": "来源"},
    ]

    def get_params(self):
        return [
            {
                "key": "max_count",
                "label": "最大条数",
                "type": "number",
                "default": 20,
                "required": False,
            }
        ]

    def crawl(self, **params):
        max_count = int(params.get("max_count", 20))
        url = "https://news.sina.com.cn/"
        resp = requests.get(url, headers=REQUEST_HEADERS, timeout=REQUEST_TIMEOUT)
        resp.encoding = "utf-8"
        soup = BeautifulSoup(resp.text, "lxml")

        results = []
        for a_tag in soup.select("a"):
            title = a_tag.get_text(strip=True)
            href = a_tag.get("href", "")
            if not title or len(title) < 8 or not href.startswith("http"):
                continue
            if "news" not in href and "finance" not in href and "tech" not in href:
                continue
            results.append({"title": title, "url": href, "source": "新浪"})
            if len(results) >= max_count:
                break

        return results
