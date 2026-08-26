"""
审计判定（Verdict）与解析。

审计团队输出统一的三态判定，驱动回滚派发：
  - 通过             -> 定稿
  - 回滚-写作        -> 写作团队修改后重新交给审计团队
  - 回滚-设计        -> 设计团队重新设计，重走 设计→写作→审计
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


class Verdict(str, Enum):
    """审计判定。"""

    PASS = "pass"
    ROLLBACK_WRITING = "rollback_writing"
    ROLLBACK_DESIGN = "rollback_design"


# 报告文本中的判定标记（顺序即解析优先级）
_MARKERS = [
    ("【回滚-设计】", Verdict.ROLLBACK_DESIGN),
    ("【回滚-写作】", Verdict.ROLLBACK_WRITING),
    ("【通过】", Verdict.PASS),
]

_VERDICT_LABELS = {
    Verdict.PASS: "【通过】",
    Verdict.ROLLBACK_WRITING: "【回滚-写作】",
    Verdict.ROLLBACK_DESIGN: "【回滚-设计】",
}


def parse_verdict(text: str) -> Verdict:
    """
    从审查报告中解析判定。

    优先读取「最后一行」的独立判定标记；若没有，则全文扫描。
    优先级：回滚-设计 > 回滚-写作 > 通过。
    无任何标记时宽松处理为「通过」（避免死循环）。
    """
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    for line in reversed(lines):
        for marker, verdict in _MARKERS:
            if marker in line:
                return verdict
    for marker, verdict in _MARKERS:
        if marker in text:
            return verdict
    return Verdict.PASS


def combine_verdicts(verdicts: List[Verdict]) -> Verdict:
    """合并多个审查员的判定：回滚-设计 > 回滚-写作 > 通过。"""
    if Verdict.ROLLBACK_DESIGN in verdicts:
        return Verdict.ROLLBACK_DESIGN
    if Verdict.ROLLBACK_WRITING in verdicts:
        return Verdict.ROLLBACK_WRITING
    return Verdict.PASS


def verdict_label(verdict: Verdict) -> str:
    """返回判定的中文标记。"""
    return _VERDICT_LABELS[verdict]


@dataclass
class AuditResult:
    """审计团队的一次审计结果。"""

    verdict: Verdict
    feedback: str
    reports: Dict[str, str] = field(default_factory=dict)
