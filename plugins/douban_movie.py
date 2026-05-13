import requests
from bs4 import BeautifulSoup

from config import REQUEST_HEADERS, REQUEST_TIMEOUT
from plugins.base import BasePlugin


class DoubanMoviePlugin(BasePlugin):
    name = "豆瓣电影Top250"
    description = "抓取豆瓣电影Top250榜单（片名、评分、简介）"
    author = "DataCrawler"
    version = "1.0"

    fields = [
        {"key": "rank", "label": "排名"},
        {"key": "title", "label": "片名"},
        {"key": "rating", "label": "评分"},
        {"key": "quote", "label": "一句话短评"},
        {"key": "url", "label": "链接"},
    ]

    def get_params(self):
        return [
            {
                "key": "max_count",
                "label": "最大条数",
                "type": "number",
                "default": 25,
                "required": False,
            }
        ]

    def crawl(self, **params):
        max_count = int(params.get("max_count", 25))
        results = []

        for start in range(0, 250, 25):
            if len(results) >= max_count:
                break
            url = f"https://movie.douban.com/top250?start={start}&filter="
            resp = requests.get(url, headers=REQUEST_HEADERS, timeout=REQUEST_TIMEOUT)
            resp.encoding = "utf-8"
            soup = BeautifulSoup(resp.text, "lxml")

            for item in soup.select(".item"):
                if len(results) >= max_count:
                    break
                rank_el = item.select_one("em")
                rank = rank_el.text if rank_el else ""
                title_el = item.select_one(".hd a span")
                title = title_el.text.strip() if title_el else ""
                rating_el = item.select_one(".rating_num")
                rating = rating_el.text.strip() if rating_el else ""
                quote_el = item.select_one(".inq")
                quote = quote_el.text.strip() if quote_el else ""
                link_el = item.select_one(".hd a")
                link = link_el["href"] if link_el else ""

                results.append({
                    "rank": rank,
                    "title": title,
                    "rating": rating,
                    "quote": quote,
                    "url": link,
                })

        return results
