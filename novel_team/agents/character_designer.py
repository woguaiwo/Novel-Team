"""
角色设计师: 负责人物设定（姓名/性格/动机/关系/弧光）。
"""

from novel_team.agents.base_agent import BaseAgent
from novel_team.prompts.templates import AgentPrompts


class CharacterDesigner(BaseAgent):
    """角色设计师：设计团队的一员，输出角色设定文档。"""

    def __init__(self, llm, temperature: float = 0.8, max_tokens: int = 6000):
        super().__init__(
            llm=llm,
            name="角色设计师",
            system_prompt=AgentPrompts.CHARACTER_DESIGNER,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    def run(self, requirements: str = "", discussion: str = "") -> str:
        """根据需求与讨论记录，输出完整角色设定。"""
        prompt = f"""
请根据以下信息，输出完整的角色设定文档。

【用户初始需求】
{requirements or "（无，请自由发挥）"}

【团队讨论记录】
{discussion or "（无）"}

请输出：
1. 核心角色（3-5 位）：姓名、身份、外貌、性格、核心动机、隐藏秘密。
2. 人物关系网。
3. 成长弧光（主要角色的变化轨迹）。

用中文撰写，结构清晰，使用 Markdown 标题分层。
""".strip()

        print(f"[{self.name}] 正在产出角色设定...")
        result = self.ask(prompt)
        print(f"[{self.name}] 角色设定完成。")
        return result
