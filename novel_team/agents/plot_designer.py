"""
情节设计师: 将大纲转化为章节细纲
"""

from novel_team.agents.base_agent import BaseAgent
from novel_team.prompts.templates import AgentPrompts


class PlotDesigner(BaseAgent):
    """
    情节设计师：为单章生成详细情节蓝图。
    输入: 故事顶层设计、前一章摘要、当前章号
    输出: 本章细纲（场景分解、冲突设计、对白提示）
    """

    def __init__(self, llm, temperature: float = 0.8, max_tokens: int = 4096):
        super().__init__(
            llm=llm,
            name="情节设计师",
            system_prompt=AgentPrompts.PLOT_DESIGNER,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    def run(
        self,
        chapter_number: int,
        story_blueprint: str,
        previous_summary: str = "",
        feedback: str = "",
    ) -> str:
        """
        为指定章节设计细纲。

        Args:
            chapter_number: 当前章节序号
            story_blueprint: 故事架构师输出的顶层设计全文
            previous_summary: 前一章的内容摘要（用于保持连贯）
            feedback: 审计团队回滚派发的修改意见（非空时据此重新设计）
        """
        feedback_section = (
            f"""
{"=" * 40}

【审计团队回滚意见】
{feedback}
"""
            if feedback
            else ""
        )
        prompt = f"""
【故事顶层设计】
{story_blueprint}

{"=" * 40}

【前一章摘要】
{previous_summary if previous_summary else "这是第一章，无前序内容。"}
{feedback_section}
{"=" * 40}

请为第 {chapter_number} 章设计详细情节细纲。
要求：
- 本章正文预计约 4000 字，细纲需覆盖足够支撑该字数的场景与细节。
- 场景之间要有明确的情绪起伏。
- 预留至少一个悬念或情感爆点。
- 若存在上述审计回滚意见，请务必针对其中问题调整细纲。
""".strip()

        print(f"[{self.name}] 正在设计第 {chapter_number} 章细纲...")
        result = self.ask(prompt)
        print(f"[{self.name}] 第 {chapter_number} 章细纲完成。")
        return result
