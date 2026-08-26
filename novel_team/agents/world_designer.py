"""
世界设计师: 负责世界观设定（时间/空间/规则/势力/氛围）。
"""

from novel_team.agents.base_agent import BaseAgent
from novel_team.prompts.templates import AgentPrompts


class WorldDesigner(BaseAgent):
    """世界设计师：设计团队的一员，输出世界观设定文档。"""

    def __init__(self, llm, temperature: float = 0.8, max_tokens: int = 6000):
        super().__init__(
            llm=llm,
            name="世界设计师",
            system_prompt=AgentPrompts.WORLD_DESIGNER,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    def run(self, requirements: str = "", discussion: str = "") -> str:
        """根据需求与讨论记录，输出完整世界观设定。"""
        prompt = f"""
请根据以下信息，输出完整的世界观设定文档。

【用户初始需求】
{requirements or "（无，请自由发挥）"}

【团队讨论记录】
{discussion or "（无）"}

请输出：
1. 时间与空间背景。
2. 核心规则（科技 / 魔法 / 社会制度等）。
3. 地理历史与势力格局。
4. 整体氛围与基调。

用中文撰写，结构清晰，使用 Markdown 标题分层。
""".strip()

        print(f"[{self.name}] 正在产出世界观设定...")
        result = self.ask(prompt)
        print(f"[{self.name}] 世界观设定完成。")
        return result
