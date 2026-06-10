"""
文风编辑: 润色语言、提升文学性
"""

from novel_team.agents.base_agent import BaseAgent
from novel_team.prompts.templates import AgentPrompts


class StyleEditor(BaseAgent):
    """
    文风编辑：对主笔作者生成的初稿进行语言润色。
    输入: 章节初稿
    输出: 润色后的完整正文
    """

    def __init__(self, llm, temperature: float = 0.6, max_tokens: int = 7000):
        super().__init__(
            llm=llm,
            name="文风编辑",
            system_prompt=AgentPrompts.STYLE_EDITOR,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    def run(self, chapter_text: str) -> str:
        """
        润色给定章节。

        Args:
            chapter_text: 待润色的章节初稿全文
        """
        prompt = f"""
请对以下章节正文进行语言润色，输出润色后的完整版本：

--- 原文开始 ---
{chapter_text}
--- 原文结束 ---

注意：
- 输出完整的润色后正文，不要只给修改意见。
- 不要改变原有情节和人物对话的核心内容。
- 保持约 {len(chapter_text)} 字的篇幅。
""".strip()

        print(f"[{self.name}] 正在润色章节...")
        result = self.ask(prompt)
        print(f"[{self.name}] 润色完成。")
        return result
