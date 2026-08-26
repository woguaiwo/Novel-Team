"""
团队层与三团队循环的单元测试（不发起真实网络请求）。
"""

from novel_team.teams.verdicts import (
    AuditResult,
    Verdict,
    combine_verdicts,
    parse_verdict,
)
from novel_team.engine.cycle import run_team_cycle


# ---------------------------------------------------------------------------
# 判定解析 / 合并
# ---------------------------------------------------------------------------

def test_parse_verdict_last_line():
    report = "发现问题……\n\n最终判定：\n【回滚-写作】"
    assert parse_verdict(report) == Verdict.ROLLBACK_WRITING


def test_parse_verdict_design():
    assert parse_verdict("【回滚-设计】") == Verdict.ROLLBACK_DESIGN


def test_parse_verdict_pass():
    assert parse_verdict("【通过】") == Verdict.PASS


def test_parse_verdict_default_pass():
    assert parse_verdict("无任何标记的报告") == Verdict.PASS


def test_parse_verdict_priority_design_over_writing():
    # 即使同时出现写作与设计标记，设计优先
    assert parse_verdict("【回滚-写作】……【回滚-设计】") == Verdict.ROLLBACK_DESIGN


def test_combine_verdicts():
    assert combine_verdicts([Verdict.PASS, Verdict.PASS]) == Verdict.PASS
    assert combine_verdicts([Verdict.PASS, Verdict.ROLLBACK_WRITING]) == Verdict.ROLLBACK_WRITING
    assert combine_verdicts(
        [Verdict.ROLLBACK_WRITING, Verdict.ROLLBACK_DESIGN]
    ) == Verdict.ROLLBACK_DESIGN


# ---------------------------------------------------------------------------
# 三团队循环（用假团队验证回滚派发状态机）
# ---------------------------------------------------------------------------

class _FakeDesignTeam:
    def __init__(self, outlines):
        self.outlines = list(outlines)
        self.calls = []

    def design_chapter(self, chapter_number, blueprint, previous_summary="", feedback=""):
        self.calls.append(feedback)
        return {"outline": self.outlines.pop(0) if len(self.outlines) > 1 else self.outlines[0]}


class _FakeWritingTeam:
    def __init__(self):
        self.calls = []

    def write(self, chapter_number, blueprint, outline, previous_text="", feedback=""):
        self.calls.append(feedback)
        return "draft", "正文"


class _FakeAuditTeam:
    def __init__(self, verdicts):
        self.verdicts = list(verdicts)
        self.calls = []

    def audit(self, chapter_number, blueprint, outline, chapter_text, previous_summaries=""):
        verdict = self.verdicts.pop(0) if len(self.verdicts) > 1 else self.verdicts[0]
        self.calls.append(verdict)
        return AuditResult(verdict=verdict, feedback="意见", reports={"checker": "报告"})


def _run(verdicts, max_design=3, max_writing=3):
    design = _FakeDesignTeam(["提纲A", "提纲B", "提纲C"])
    writing = _FakeWritingTeam()
    audit = _FakeAuditTeam(verdicts)
    result = run_team_cycle(
        design_team=design,
        writing_team=writing,
        audit_team=audit,
        chapter_number=1,
        blueprint="蓝图",
        max_design=max_design,
        max_writing=max_writing,
    )
    return result, design, writing, audit


def test_cycle_pass_immediately():
    result, design, writing, audit = _run([Verdict.PASS])
    assert result["verdict"] == "pass"
    assert result["final"] == "正文"
    assert len(design.calls) == 1
    assert len(writing.calls) == 1
    assert len(audit.calls) == 1


def test_cycle_rollback_writing_then_pass():
    result, design, writing, audit = _run([Verdict.ROLLBACK_WRITING, Verdict.PASS])
    assert result["verdict"] == "pass"
    assert result["writing_iterations"] == 2
    # 设计只做一次，写作做了两次（初稿 + 一次修改）
    assert len(design.calls) == 1
    assert len(writing.calls) == 2
    assert len(audit.calls) == 2


def test_cycle_rollback_design_then_pass():
    result, design, writing, audit = _run([Verdict.ROLLBACK_DESIGN, Verdict.PASS])
    assert result["verdict"] == "pass"
    assert result["design_iterations"] == 2
    # 设计做了两次（初稿 + 重设计），每次都重新走写作
    assert len(design.calls) == 2
    assert len(writing.calls) == 2
    assert len(audit.calls) == 2


def test_cycle_writing_exhausted():
    result, design, writing, audit = _run(
        [Verdict.ROLLBACK_WRITING, Verdict.ROLLBACK_WRITING, Verdict.ROLLBACK_WRITING],
        max_writing=2,
    )
    assert result["note"] == "写作迭代达上限，采用当前稿"
    assert result["writing_iterations"] == 2


def test_cycle_design_exhausted():
    result, design, writing, audit = _run(
        [Verdict.ROLLBACK_DESIGN, Verdict.ROLLBACK_DESIGN],
        max_design=2,
    )
    assert result["note"] == "设计迭代达上限，采用当前稿"
    assert result["design_iterations"] == 2
