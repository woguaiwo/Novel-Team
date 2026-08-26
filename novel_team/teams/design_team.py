"""
设计团队：负责小说的前期构思设计。

职工角色（可扩展，新增角色时 add_member 并在对应方法中编排即可）：
  - architect        故事架构师：顶层设计（世界观 / 人物 / 大纲）
  - plot_designer    情节设计师：单章细纲
  - 【预留】素材研究员 / 世界观盘点员 / 逻辑设计师 ...
"""

from novel_team.teams.base_team import Team


class DesignTeam(Team):
    """设计团队：提纲 / 世界观 / 逻辑 / 素材。"""

    def design_novel(
        self,
        title: str,
        genre: str,
        chapters: int,
        words_per_chapter: int,
        extra_requirements: str = "",
    ) -> str:
        """全局设计：产出小说顶层设计蓝图。"""
        return self.member("architect").run(
            title=title,
            genre=genre,
            chapters=chapters,
            words_per_chapter=words_per_chapter,
            extra_requirements=extra_requirements,
        )

    def design_chapter(
        self,
        chapter_number: int,
        blueprint: str,
        previous_summary: str = "",
        feedback: str = "",
    ) -> dict:
        """
        单章设计：产出本章设计包（至少包含 outline，可扩展更多产物）。

        feedback 为审计团队回滚派发的意见；非空时据此重新设计。
        """
        package = {
            "outline": self.member("plot_designer").run(
                chapter_number=chapter_number,
                story_blueprint=blueprint,
                previous_summary=previous_summary,
                feedback=feedback,
            ),
        }

        # 扩展点：后续新增"素材研究员 / 世界观盘点员 / 逻辑设计师"等角色时，
        # 在此调用其 run() 并把产物并入 package，例如：
        #   if self.has("material_collector"):
        #       package["materials"] = self.member("material_collector").run(
        #           chapter_number=chapter_number, blueprint=blueprint,
        #           previous_summary=previous_summary, feedback=feedback,
        #       )
        return package
