"""
大纲编排师: 负责分章 / 分节 / 篇幅控制 / 分镜，产出完整故事大纲；也是群聊主持人。
"""

from novel_team.agents.base_agent import BaseAgent
from novel_team.prompts.templates import AgentPrompts


class OutlineOrchestrator(BaseAgent):
    """大纲编排师：设计团队的一员，产出完整故事大纲，并可合并多版大纲。"""

    def __init__(self, llm, temperature: float = 0.7, max_tokens: int = 16000):
        super().__init__(
            llm=llm,
            name="大纲编排师",
            system_prompt=AgentPrompts.OUTLINE_ORCHESTRATOR,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    def run(
        self,
        requirements: str = "",
        character_design: str = "",
        world_design: str = "",
        story_design: str = "",
        chapters: int = 5,
        words_per_chapter: int = 4000,
        emphasis: str = "",
    ) -> str:
        """根据角色/世界/故事设计，输出完整故事大纲（分章/分节/篇幅/分镜）。"""
        emphasis_line = f"\n本版侧重：{emphasis}" if emphasis else ""
        prompt = f"""
请根据以下信息，输出完整的故事大纲。

【用户需求】
{requirements or "（无）"}

【角色设定】
{character_design or "（无）"}

【世界观设定】
{world_design or "（无）"}

【故事设计】
{story_design or "（无）"}

【大纲要求】
- 共 {chapters} 章，每章约 {words_per_chapter} 字。{emphasis_line}
- 按章划分，每章包含：
  1. 本章目标（本章要推动的主线/支线）
  2. 分节（小节标题 + 内容要点）
  3. 篇幅分配（每节约多少字 / 占比）
  4. 分镜（场景级：场景序号、地点、出场人物、动作与情绪、转场）
  5. 本章结尾钩子 / 悬念

请用中文撰写，信息密度高，结构清晰，使用 Markdown 标题分层。
""".strip()

        print(f"[{self.name}] 正在编排故事大纲...")
        result = self.ask(prompt)
        print(f"[{self.name}] 故事大纲完成。")
        return result

    def merge(self, outline_a: str, outline_b: str) -> str:
        """吸取两版大纲各自优点，合并产出唯一一版完整故事大纲。"""
        prompt = f"""
以下是两位大纲编排师独立产出的两版故事大纲，请吸取各自优点，合并产出唯一一版完整故事大纲。

【大纲 A】
{outline_a}

【大纲 B】
{outline_b}

合并要求：
- 保留两版中更优的章节结构、分节、篇幅控制与分镜设计。
- 消除重复与矛盾，形成一份连贯、完整、可直接执行的故事大纲。
- 输出格式与两版一致：分章、分节、篇幅分配、分镜、钩子。
""".strip()

        print(f"[{self.name}] 正在合并两版大纲...")
        result = self.ask(prompt)
        print(f"[{self.name}] 大纲合并完成。")
        return result
