from __future__ import annotations
from typing import Any


class BasePlugin:
    """插件基类 — 所有数据采集插件必须继承此类"""

    # 插件元信息
    name: str = "基础插件"
    description: str = ""
    author: str = ""
    version: str = "1.0"

    # 数据字段定义（用于表头/导出）
    # 例: [{"key": "title", "label": "标题"}, {"key": "url", "label": "链接"}]
    fields: list[dict[str, str]] = []

    def get_params(self) -> list[dict[str, Any]]:
        """返回用户可配置的参数列表

        每个参数格式:
        {
            "key": "page",         # 参数名
            "label": "页数",       # 显示名称
            "type": "number",      # 类型: text / number / select
            "default": 1,          # 默认值
            "required": True,      # 是否必填
            "options": [...]       # type=select 时的选项
        }
        """
        return []

    def crawl(self, **params) -> list[dict[str, Any]]:
        """执行采集，返回数据列表（每项为一个dict）"""
        raise NotImplementedError

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "description": self.description,
            "author": self.author,
            "version": self.version,
            "params": self.get_params(),
            "fields": self.fields,
        }
