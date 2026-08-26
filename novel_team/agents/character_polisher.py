"""
人物润色师: 负责人物相关润色（细节/对话/外观/行为/心理/神态）。
"""

from novel_team.agents.base_agent import BaseAgent
from novel_team.prompts.templates import AgentPrompts


class CharacterPolisher(BaseAgent):
    """人物润色师：写作团队的一员，润色人物细节与对白。"""

    def __init__(self, llm, temperature: float = 0.7, max_tokens: int = 16000):
        super().__init__(
            llm=llm,
            name="人物润色师",
            system_prompt=AgentPrompts.CHARACTER_POLISHER,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    def run(self, chapter_text: str) -> str:
        prompt = f"""
请对以下章节正文进行"人物润色"，输出润色后的完整版本：

--- 原文开始 ---
{chapter_text}
--- 原文结束 ---

要求：
- 输出完整的润色后正文，不要只给修改意见。
- 保持情节与环境基本不变，只增强人物细节、对白、心理、神态。
- 字数尽量维持原量（约 {len(chapter_text)} 字，±10%）。
""".strip()

        print(f"[{self.name}] 正在润色人物细节...")
        result = self.ask(prompt)
        print(f"[{self.name}] 人物润色完成。")
        return result
