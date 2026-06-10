"""
逻辑审查员: 检查设定一致性与情节合理性
"""

from novel_team.agents.base_agent import BaseAgent
from novel_team.prompts.templates import AgentPrompts


class ContinuityChecker(BaseAgent):
    """
    逻辑审查员：审查章节在整体故事中的合理性。
    输入: 故事顶层设计 + 已生成章节全文
    输出: 审查报告（通过/建议优化/需修改）
    """

    def __init__(self, llm, temperature: float = 0.4, max_tokens: int = 4096):
        super().__init__(
            llm=llm,
            name="逻辑审查员",
            system_prompt=AgentPrompts.CONTINUITY_CHECKER,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    def run(
        self,
        chapter_number: int,
        story_blueprint: str,
        chapter_text: str,
        previous_summaries: str = "",
    ) -> str:
        """
        审查单章内容。

        Args:
            chapter_number: 当前章节序号
            story_blueprint: 故事顶层设计
            chapter_text: 当前章节全文
            previous_summaries: 前面所有章节的摘要（可选）
        """
        prompt = f"""
【故事顶层设计】
{story_blueprint}

{"=" * 40}

【前文章节摘要】
{previous_summaries if previous_summaries else "（无）"}

{"=" * 40}

【待审查章节：第 {chapter_number} 章】
{chapter_text}

请输出审查报告。
""".strip()

        print(f"[{self.name}] 正在审查第 {chapter_number} 章...")
        result = self.ask(prompt)
        print(f"[{self.name}] 审查完成。")
        return result
