"""
主笔作者: 将细纲转化为完整章节正文
"""

from novel_team.agents.base_agent import BaseAgent
from novel_team.prompts.templates import AgentPrompts


class LeadWriter(BaseAgent):
    """
    主笔作者：根据细纲撰写完整章节正文。
    输入: 世界观、人物设定、本章细纲、前文关键信息
    输出: 约4000字的章节正文
    """

    def __init__(self, llm, temperature: float = 0.85, max_tokens: int = 7000):
        super().__init__(
            llm=llm,
            name="主笔作者",
            system_prompt=AgentPrompts.LEAD_WRITER,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    def run(
        self,
        chapter_number: int,
        story_blueprint: str,
        chapter_outline: str,
        previous_text: str = "",
        continuity_notes: str = "",
    ) -> str:
        """
        撰写单章正文。

        Args:
            chapter_number: 当前章节序号
            story_blueprint: 故事顶层设计（包含世界观、人物）
            chapter_outline: 本章细纲
            previous_text: 前一章的最后 500 字左右（用于衔接）
            continuity_notes: 逻辑审查员的审查意见（如有）
        """
        continuity_section = f"【逻辑审查意见】\n{continuity_notes}\n" if continuity_notes else ""
        prompt = f"""
【故事顶层设计】
{story_blueprint}

{"=" * 40}

【本章细纲】
{chapter_outline}

{"=" * 40}

【前章衔接段落】
{previous_text if previous_text else "（本章为开篇第一章）"}

{"=" * 40}

{continuity_section}
请严格依据以上信息，撰写第 {chapter_number} 章的完整正文。
要求：
- 纯叙事文本，不要使用 Markdown 标题、列表。
- 字数约 4000 汉字。
- 开头吸引人，结尾留有余韵。
""".strip()

        print(f"[{self.name}] 正在撰写第 {chapter_number} 章正文...")
        result = self.ask(prompt)
        print(f"[{self.name}] 第 {chapter_number} 章初稿完成。")
        return result
