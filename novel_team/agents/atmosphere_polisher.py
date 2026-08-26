"""
氛围润色师: 负责场景氛围 / 环境描写 / 五感 / 画面感润色。
"""

from novel_team.agents.base_agent import BaseAgent
from novel_team.prompts.templates import AgentPrompts


class AtmospherePolisher(BaseAgent):
    """氛围润色师：写作团队的一员，润色场景氛围。"""

    def __init__(self, llm, temperature: float = 0.6, max_tokens: int = 16000):
        super().__init__(
            llm=llm,
            name="氛围润色师",
            system_prompt=AgentPrompts.ATMOSPHERE_POLISHER,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    def run(self, chapter_text: str) -> str:
        prompt = f"""
请对以下章节正文进行"氛围润色"，输出润色后的完整版本：

--- 原文开始 ---
{chapter_text}
--- 原文结束 ---

要求：
- 输出完整的润色后正文，不要只给修改意见。
- 保持情节、人物、对白不变，只增强场景氛围与感官细节。
- 字数尽量维持原量（约 {len(chapter_text)} 字，±10%）。
""".strip()

        print(f"[{self.name}] 正在润色场景氛围...")
        result = self.ask(prompt)
        print(f"[{self.name}] 氛围润色完成。")
        return result
