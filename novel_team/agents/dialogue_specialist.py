"""
对话专家: 优化对白质量，让角色更鲜活
"""

from novel_team.agents.base_agent import BaseAgent
from novel_team.prompts.templates import AgentPrompts


class DialogueSpecialist(BaseAgent):
    """
    对话专家：专项优化章节中的对白设计。
    输入: 章节正文
    输出: 对白优化后的完整正文
    """

    def __init__(self, llm, temperature: float = 0.7, max_tokens: int = 6000):
        super().__init__(
            llm=llm,
            name="对话专家",
            system_prompt=AgentPrompts.DIALOGUE_SPECIALIST,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    def run(self, chapter_text: str) -> str:
        """
        优化章节对白。

        Args:
            chapter_text: 待优化的章节正文
        """
        prompt = f"""
请对以下章节中的对白进行专项优化，输出优化后的完整正文：

--- 原文开始 ---
{chapter_text}
--- 原文结束 ---

要求：
- 输出完整的章节正文，不只是对白部分。
- 保持叙事段落基本不变，重点优化对话的个性化、潜台词与动作穿插。
- 不要添加任何点评或标记。
""".strip()

        print(f"[{self.name}] 正在优化对白...")
        result = self.ask(prompt)
        print(f"[{self.name}] 对白优化完成。")
        return result
