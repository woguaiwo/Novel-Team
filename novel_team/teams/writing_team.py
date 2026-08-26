"""
写作团队：负责将设计落地为章节正文。

职工角色（可扩展）：
  - writer              主笔作者：正文撰写 / 篇幅控制 / 描述方式 / 语气
  - editor              文风编辑：语言润色
  - dialogue_specialist 对话专家：对白与语气
  - 【预留】篇幅控制员 / 语气调校员 / 描述风格师 ...

写稿流水线：主笔作者成稿 -> 依次经过 POLISH_ROLES 中的润色角色。
"""

from novel_team.teams.base_team import Team


class WritingTeam(Team):
    """写作团队：具体写作 / 语言润色 / 篇幅控制 / 语气 / 描述方式。"""

    # 润色步骤（顺序执行，可扩展）：新增润色角色时在此追加角色名即可。
    POLISH_ROLES = ["atmosphere_polisher", "character_polisher", "plot_polisher"]

    def write(
        self,
        chapter_number: int,
        blueprint: str,
        outline: str,
        previous_text: str = "",
        feedback: str = "",
    ):
        """
        产出（可能带反馈的）章节正文。

        feedback 为审计团队回滚派发的意见（或设计团队的回滚意见），
        非空时主笔作者据此改写。

        Returns:
            (draft, final_text) —— draft 为主笔初稿，final_text 为润色后的定稿。
        """
        draft = self.member("writer").run(
            chapter_number=chapter_number,
            story_blueprint=blueprint,
            chapter_outline=outline,
            previous_text=previous_text,
            continuity_notes=feedback,
        )
        text = draft
        for role in self.POLISH_ROLES:
            if self.has(role):
                text = self.member(role).run(chapter_text=text)
        return draft, text
