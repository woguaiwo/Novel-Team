"""
三团队协作循环：设计 → 写作 → 审计，支持回滚派发。

流程：
  1. 设计团队出本章细纲（design_pkg）。
  2. 写作团队成稿。
  3. 审计团队审查并给出判定：
     - 通过         -> 定稿
     - 回滚-写作    -> 写作团队按反馈修改，重新交给审计团队
     - 回滚-设计    -> 设计团队按反馈重新设计，重走 设计→写作→审计

为避免死循环，分别设置设计迭代与写作迭代上限。
"""

from typing import Dict, Optional

from novel_team.teams.verdicts import AuditResult, Verdict


def run_team_cycle(
    design_team,
    writing_team,
    audit_team,
    chapter_number: int,
    blueprint: str,
    previous_text: str = "",
    previous_summary: str = "",
    prev_summaries: str = "",
    max_design: int = 3,
    max_writing: int = 3,
) -> Dict:
    """
    运行单章的三团队协作循环，返回本章产物字典。

    返回字典包含：chapter, outline, draft, final, verdict, review, reports,
    design_iterations, writing_iterations, note，以及设计包中的其它产物。
    """
    max_design = max(1, max_design)
    max_writing = max(1, max_writing)

    design_feedback = ""
    outline = ""
    draft = ""
    text = ""
    final_audit: Optional[AuditResult] = None
    design_extras: Dict = {}
    writing_rounds = 0

    for design_round in range(1, max_design + 1):
        design_pkg = design_team.design_chapter(
            chapter_number=chapter_number,
            blueprint=blueprint,
            previous_summary=previous_summary,
            feedback=design_feedback,
        )
        outline = design_pkg.get("outline", "")
        design_extras = {k: v for k, v in design_pkg.items() if k != "outline"}

        draft, text = writing_team.write(
            chapter_number=chapter_number,
            blueprint=blueprint,
            outline=outline,
            previous_text=previous_text,
            feedback=design_feedback,
        )

        for writing_round in range(1, max_writing + 1):
            writing_rounds = writing_round
            audit = audit_team.audit(
                chapter_number=chapter_number,
                blueprint=blueprint,
                outline=outline,
                chapter_text=text,
                previous_summaries=prev_summaries,
            )
            final_audit = audit

            if audit.verdict == Verdict.PASS:
                return _build_result(
                    chapter_number, outline, draft, text, final_audit,
                    design_round, writing_round, "通过", design_extras,
                )

            if audit.verdict == Verdict.ROLLBACK_WRITING:
                # 回滚到写作团队：按反馈修改后重新交给审计团队
                draft, text = writing_team.write(
                    chapter_number=chapter_number,
                    blueprint=blueprint,
                    outline=outline,
                    previous_text=previous_text,
                    feedback=audit.feedback,
                )
                continue

            # 回滚到设计团队：重新走一遍 设计→写作→审计
            design_feedback = audit.feedback
            break
        else:
            # 写作迭代达到上限仍未通过
            return _build_result(
                chapter_number, outline, draft, text, final_audit,
                design_round, max_writing, "写作迭代达上限，采用当前稿", design_extras,
            )

    # 设计迭代达到上限
    return _build_result(
        chapter_number, outline, draft, text, final_audit,
        max_design, writing_rounds, "设计迭代达上限，采用当前稿", design_extras,
    )


def _build_result(
    chapter_number: int,
    outline: str,
    draft: str,
    text: str,
    audit: Optional[AuditResult],
    design_round: int,
    writing_round: int,
    note: str,
    design_extras: Dict,
) -> Dict:
    result = {
        "chapter": chapter_number,
        "outline": outline,
        "draft": draft,
        "final": text,
        "verdict": audit.verdict.value if audit else "",
        "review": audit.feedback if audit else "",
        "reports": audit.reports if audit else {},
        "design_iterations": design_round,
        "writing_iterations": writing_round,
        "note": note,
    }
    result.update(design_extras)
    return result
