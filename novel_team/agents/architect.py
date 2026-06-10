"""
故事架构师: 负责世界观、人物、大纲
"""

from novel_team.agents.base_agent import BaseAgent
from novel_team.prompts.templates import AgentPrompts


class StoryArchitect(BaseAgent):
    """
    故事架构师：创作小说顶层设计。
    输入: 题材、风格、字数要求等
    输出: 世界观 + 人物设定 + 分章大纲
    """

    def __init__(self, llm, temperature: float = 0.8, max_tokens: int = 4096):
        super().__init__(
            llm=llm,
            name="故事架构师",
            system_prompt=AgentPrompts.ARCHITECT,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    def run(
        self,
        title: str,
        genre: str,
        chapters: int,
        words_per_chapter: int,
        extra_requirements: str = "",
    ) -> str:
        """
        生成完整的故事顶层设计。

        Args:
            title: 小说暂定标题
            genre: 题材类型
            chapters: 预计章节数
            words_per_chapter: 每章目标字数
            extra_requirements: 用户的额外要求
        """
        prompt = f"""
请为以下小说项目进行顶层设计：

- 标题：{title}
- 题材：{genre}
- 预计章节数：{chapters} 章
- 每章字数：约 {words_per_chapter} 字
- 语言：中文

额外要求：
{extra_requirements if extra_requirements else "无特殊要求，请自由发挥，力求创新。"}

请严格按照系统提示中的三部分格式输出。
""".strip()

        print(f"[{self.name}] 正在构思世界观与大纲...")
        result = self.ask(prompt)
        print(f"[{self.name}] 顶层设计完成。")
        return result
