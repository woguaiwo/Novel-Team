"""
智能体基类: 所有角色的抽象基础
"""

from abc import ABC, abstractmethod
from typing import Optional
from novel_team.engine.base_llm import BaseLLM
from novel_team.utils.experience import experience_for


class BaseAgent(ABC):
    """
    所有创作智能体的抽象基类。
    每个子类需实现 `run` 方法，定义其具体的创作/审查任务。
    依赖注入任意的 BaseLLM 后端（本地模型或 OpenAI 兼容 API）。
    """

    def __init__(
        self,
        llm: BaseLLM,
        name: str,
        system_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ):
        self.llm = llm
        self.name = name
        self.system_prompt = system_prompt
        self.temperature = temperature
        self.max_tokens = max_tokens

    def ask(self, user_prompt: str) -> str:
        """向LLM发送请求并获取回复（自动注入经验库经验）。"""
        return self.llm.chat(
            system_prompt=self._system_prompt_with_experience(),
            user_prompt=user_prompt,
            temperature=self.temperature,
            max_new_tokens=self.max_tokens,
        )

    def _system_prompt_with_experience(self) -> str:
        """把经验库中与本智能体相关的经验追加到系统提示词。"""
        experience = experience_for(self.name)
        if experience:
            return self.system_prompt + "\n\n" + experience
        return self.system_prompt

    @abstractmethod
    def run(self, **kwargs) -> str:
        """
        执行智能体的核心任务。
        子类需实现此方法，并根据需要接收上下文参数。
        """
        pass

    def __repr__(self):
        return f"<{self.__class__.__name__} name='{self.name}'>"
