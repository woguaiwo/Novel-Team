"""
经验库加载器。

各智能体在运行时自动查阅经验库，把相关经验注入系统提示词，沉淀用户反馈与教训。
经验库文件：config/experience_base.yaml（键 = 智能体名称；_global = 所有智能体通用）。
"""

import os
from typing import List, Optional

import yaml

_cache: Optional[dict] = None


def _default_path() -> str:
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    return os.path.join(base_dir, "config", "experience_base.yaml")


def load_experience_base(path: Optional[str] = None) -> dict:
    """加载经验库（带缓存）。"""
    global _cache
    if _cache is not None:
        return _cache
    if path is None:
        path = _default_path()
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            _cache = yaml.safe_load(f) or {}
    else:
        _cache = {}
    return _cache


def experience_for(name: str, global_key: str = "_global") -> str:
    """返回某智能体应遵守的经验文本（全局 + 该智能体专属）。"""
    base = load_experience_base()
    lessons: List[str] = []
    for key in (global_key, name):
        items = base.get(key) or []
        if isinstance(items, str):
            items = [items]
        lessons.extend(items)
    if not lessons:
        return ""
    lines = [f"- {item}" for item in lessons]
    return "【经验库 · 必须遵守】\n" + "\n".join(lines)
