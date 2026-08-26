"""
设计团队：负责小说的前期构思设计。

成员（可扩展）：
  - character_designer   角色设计师：人物设定
  - world_designer       世界设计师：世界观设定
  - story_designer       故事设计师：故事设计
  - outline_orchestrator 大纲编排师：分章/分节/篇幅/分镜（群聊主持人）
  - plot_designer        情节设计师：单章细纲（写作阶段使用）

工作流（design_novel）：
  1. 群聊讨论：各角色围绕人设提问/答疑/记录注意事项，大纲编排师判定收敛，用户可插入。
  2. 流水线：角色设计师 + 世界设计师（并行）→ 故事设计师 → 大纲编排师×2（独立）
     → 合并产出完整故事大纲。
"""

from concurrent.futures import ThreadPoolExecutor

from novel_team.teams.base_team import Team
from novel_team.teams.group_chat import GroupChat


class DesignTeam(Team):
    """设计团队：提纲 / 世界观 / 逻辑 / 素材 / 故事大纲。"""

    # 群聊发言顺序（主持人 outline_orchestrator 除外，每轮最后发言）
    CHAT_ORDER = ["character_designer", "world_designer", "story_designer"]
    FACILITATOR_ROLE = "outline_orchestrator"

    def __init__(self, name: str = "design", max_discussion_rounds: int = 3):
        super().__init__(name)
        self.max_discussion_rounds = max_discussion_rounds
        self.last_chat = None  # 最近一次群聊记录（供外部保存/展示）

    # ------------------------------------------------------------------
    # 群聊讨论
    # ------------------------------------------------------------------
    def discuss(self, initial_context: str = "", user_input_fn=None):
        """运行群聊讨论，返回聊天结果字典（history/rounds/converged）。"""
        participants = [
            (role, self.member(role)) for role in self.CHAT_ORDER if self.has(role)
        ]
        facilitator = (self.FACILITATOR_ROLE, self.member(self.FACILITATOR_ROLE))
        chat = GroupChat(
            participants=participants,
            facilitator=facilitator,
            max_rounds=self.max_discussion_rounds,
        )
        result = chat.run(initial_context=initial_context, user_input_fn=user_input_fn)
        self.last_chat = result
        return result

    # ------------------------------------------------------------------
    # 全局设计：群聊 → 流水线 → 完整故事大纲
    # ------------------------------------------------------------------
    def design_novel(
        self,
        title: str,
        genre: str,
        chapters: int,
        words_per_chapter: int,
        extra_requirements: str = "",
        user_input_fn=None,
    ) -> str:
        """产出完整故事大纲（含角色/世界/故事/大纲），并记录群聊。"""
        requirements = self._format_requirements(
            title, genre, chapters, words_per_chapter, extra_requirements
        )

        print(f"\n{'=' * 60}")
        print(f"💬 设计团队群聊讨论开始（主持人：大纲编排师）")
        print(f"{'=' * 60}")
        chat_result = self.discuss(initial_context=requirements, user_input_fn=user_input_fn)
        discussion = self._render_chat(chat_result["history"])
        print(f"\n💬 群聊讨论结束（共 {chat_result['rounds']} 轮，收敛={'是' if chat_result['converged'] else '否'}）")

        print(f"\n{'=' * 60}")
        print(f"🏭 设计流水线开始")
        print(f"{'=' * 60}")

        # 1) 角色设计师 + 世界设计师（并行）
        character_designer = self.member("character_designer")
        world_designer = self.member("world_designer")
        with ThreadPoolExecutor(max_workers=2) as ex:
            f_char = ex.submit(character_designer.run, requirements, discussion)
            f_world = ex.submit(world_designer.run, requirements, discussion)
            character_design = f_char.result()
            world_design = f_world.result()

        # 2) 故事设计师
        story_design = self.member("story_designer").run(
            requirements=requirements,
            character_design=character_design,
            world_design=world_design,
            discussion=discussion,
        )

        # 3) 大纲编排师 ×2 独立编排，随后合并
        orchestrator = self.member("outline_orchestrator")
        with ThreadPoolExecutor(max_workers=2) as ex:
            f_a = ex.submit(
                orchestrator.run,
                requirements, character_design, world_design, story_design,
                chapters, words_per_chapter, "节奏与每章钩子/悬念",
            )
            f_b = ex.submit(
                orchestrator.run,
                requirements, character_design, world_design, story_design,
                chapters, words_per_chapter, "伏笔铺排与人物弧光",
            )
            outline_a = f_a.result()
            outline_b = f_b.result()

        merged_outline = orchestrator.merge(outline_a, outline_b)

        # 组合成完整故事大纲
        blueprint = (
            f"# 角色设定\n\n{character_design}\n\n"
            f"# 世界观设定\n\n{world_design}\n\n"
            f"# 故事设计\n\n{story_design}\n\n"
            f"# 完整故事大纲\n\n{merged_outline}"
        )
        return blueprint

    # ------------------------------------------------------------------
    # 单章设计（写作阶段使用）
    # ------------------------------------------------------------------
    def design_chapter(
        self,
        chapter_number: int,
        blueprint: str,
        previous_summary: str = "",
        feedback: str = "",
    ) -> dict:
        """单章设计：产出本章细纲。"""
        package = {
            "outline": self.member("plot_designer").run(
                chapter_number=chapter_number,
                story_blueprint=blueprint,
                previous_summary=previous_summary,
                feedback=feedback,
            ),
        }
        # 扩展点：后续新增"素材研究员/世界观盘点员"等角色时，在此并入产物。
        return package

    # ------------------------------------------------------------------
    # 工具
    # ------------------------------------------------------------------
    @staticmethod
    def _format_requirements(title, genre, chapters, words_per_chapter, extra) -> str:
        return (
            f"我们要创作一部小说《{title}》，题材：{genre}，预计 {chapters} 章，"
            f"每章约 {words_per_chapter} 字。"
            + (f"\n额外要求：{extra}" if extra else "")
        )

    @staticmethod
    def _render_chat(history) -> str:
        lines = [f"[{entry['display_name']}] {entry['content']}" for entry in history]
        return "\n\n".join(lines)
