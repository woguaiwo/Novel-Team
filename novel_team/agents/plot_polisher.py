"""
情节润色师: 从读者视角润色剧情（吸引力/疑点/趣味点/爽点/期待感）。
"""

from novel_team.agents.base_agent import BaseAgent
from novel_team.prompts.templates import AgentPrompts


class PlotPolisher(BaseAgent):
    """情节润色师：写作团队的一员，从读者视角润色剧情吸引力。"""

    def __init__(self, llm, temperature: float = 0.7, max_tokens: int = 16000):
        super().__init__(
            llm=llm,
            name="情节润色师",
            system_prompt=AgentPrompts.PLOT_POLISHER,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    def run(self, chapter_text: str) -> str:
        prompt = f"""
请对以下章节正文进行"剧情润色"（站在读者视角），输出润色后的完整版本：

--- 原文开始 ---
{chapter_text}
--- 原文结束 ---

要求：
- 输出完整的润色后正文，不要只给修改意见。
- 不改变主线剧情与人物命运，只增强节奏、悬念、吸引力与期待感。
- 字数尽量维持原量（约 {len(chapter_text)} 字，±10%）。
""".strip()

        print(f"[{self.name}] 正在润色剧情吸引力...")
        result = self.ask(prompt)
        print(f"[{self.name}] 情节润色完成。")
        return result
