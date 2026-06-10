"""
文本工具函数
"""

import re


def count_chinese_words(text: str) -> int:
    """
    统计文本中的中文字符数（作为字数近似值）。
    英文单词按空格分词后每个单词计1。
    """
    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
    # 简单处理英文单词
    english_words = len(re.findall(r'[a-zA-Z]+', text))
    return chinese_chars + english_words


def extract_summary(text: str, max_chars: int = 300) -> str:
    """从文本开头提取摘要，截断到句末。"""
    snippet = text[:max_chars]
    last_period = max(snippet.rfind("。"), snippet.rfind("！"), snippet.rfind("？"))
    if last_period > 0:
        snippet = snippet[: last_period + 1]
    return snippet


def split_paragraphs(text: str) -> list:
    """按空行分割段落。"""
    return [p.strip() for p in text.split("\n\n") if p.strip()]
