"""
审计团队：负责审查产品（构思 / 逻辑 / 语言 / 篇幅等），并产出回滚判定。

职工角色（可扩展）：
  - continuity_checker 逻辑审查员：构思 / 设定一致性 / 情节合理性
  - 【预留】语言审查员 / 篇幅审查员 / 产品质量审查员 ...

审计流程：依次运行 AUDITOR_ROLES 中的所有审查角色，合并判定为统一回滚决策。
"""

from novel_team.teams.base_team import Team
from novel_team.teams.verdicts import (
    AuditResult,
    Verdict,
    combine_verdicts,
    parse_verdict,
    verdict_label,
)


class AuditTeam(Team):
    """审计团队：审查产品并决定 通过 / 回滚-写作 / 回滚-设计。"""

    # 审计角色清单（顺序执行，可扩展）：新增审查角色时在此追加角色名，
    # 并在 _run_auditor 中按其接口调用即可。
    AUDITOR_ROLES = ["continuity_checker"]

    def audit(
        self,
        chapter_number: int,
        blueprint: str,
        outline: str,
        chapter_text: str,
        previous_summaries: str = "",
    ) -> AuditResult:
        """对章节进行审查，返回统一判定与反馈。"""
        reports = {}
        verdicts = []
        for role in self.AUDITOR_ROLES:
            if not self.has(role):
                continue
            report = self._run_auditor(
                role, chapter_number, blueprint, outline, chapter_text, previous_summaries
            )
            reports[role] = report
            verdicts.append(parse_verdict(report))

        verdict = combine_verdicts(verdicts)
        feedback = self._format_feedback(reports, verdict)
        return AuditResult(verdict=verdict, feedback=feedback, reports=reports)

    def _run_auditor(self, role, chapter_number, blueprint, outline, chapter_text, previous_summaries):
        """按角色接口调用审查员（扩展点：新增角色时在此补充分支）。"""
        if role == "continuity_checker":
            return self.member(role).run(
                chapter_number=chapter_number,
                story_blueprint=blueprint,
                chapter_text=chapter_text,
                previous_summaries=previous_summaries,
            )
        # 扩展点：其它审查角色可在此按其各自签名调用，例如：
        # if role == "quality_reviewer":
        #     return self.member(role).run(chapter_text=chapter_text, outline=outline)
        return self.member(role).run(
            chapter_number=chapter_number,
            story_blueprint=blueprint,
            chapter_outline=outline,
            chapter_text=chapter_text,
            previous_summaries=previous_summaries,
        )

    @staticmethod
    def _format_feedback(reports, verdict: Verdict) -> str:
        """把各审查员报告合并为统一反馈，末尾给出综合判定。"""
        parts = []
        for role, report in reports.items():
            parts.append(f"【{role}】\n{report}")
        parts.append(f"综合判定：{verdict_label(verdict)}")
        return "\n\n".join(parts)
