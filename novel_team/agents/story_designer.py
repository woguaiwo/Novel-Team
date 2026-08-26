"""
故事设计师: 负责故事设计（主题/主线冲突/起承转合/伏笔/悬念）。
"""

from novel_team.agents.base_agent import BaseAgent
from novel_team.prompts.templates import AgentPrompts


class StoryDesigner(BaseAgent):
    """故事设计师：设计团队的一员，输出故事设计文档。"""

    def __init__(self, llm, temperature: float = 0.8, max_tokens: int = 6000):
        super().__init__(
            llm=llm,
            name="故事设计师",
            system_prompt=AgentPrompts.STORY_DESIGNER,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    def run(
        self,
        requirements: str = "",
        character_design: str = "",
        world_design: str = "",
        discussion: str = "",
    ) -> str:
        """根据需求、角色、世界与讨论记录，输出故事设计。"""
        prompt = f"""
请根据以下信息，输出完整的故事设计文档。

【用户初始需求】
{requirements or "（无，请自由发挥）"}

【角色设定】
{character_design or "（无）"}

【世界观设定】
{world_design or "（无）"}

【团队讨论记录】
{discussion or "（无）"}

请输出：
1. 主题立意。
2. 主线冲突与核心矛盾。
3. 起承转合的整体脉络。
4. 情感爆点与悬念节奏。
5. 伏笔与回收计划。

用中文撰写，结构清晰，使用 Markdown 标题分层。
""".strip()

        print(f"[{self.name}] 正在产出故事设计...")
        result = self.ask(prompt)
        print(f"[{self.name}] 故事设计完成。")
        return result
