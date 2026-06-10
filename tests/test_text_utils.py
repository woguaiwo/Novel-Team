"""
文本工具单元测试
"""

from novel_team.utils.text_utils import count_chinese_words, extract_summary


def test_count_chinese_words():
    assert count_chinese_words("你好世界") == 4
    assert count_chinese_words("Hello 世界") == 3  # Hello + 世界(2)
    assert count_chinese_words("") == 0


def test_extract_summary():
    text = "这是一个测试句子。这是第二句。这是第三句。"
    result = extract_summary(text, max_chars=10)
    assert result == "这是一个测试句子。"
