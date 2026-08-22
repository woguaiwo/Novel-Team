"""
LLM 后端统一抽象接口。

所有后端（本地模型 / OpenAI 兼容 API）实现相同的方法签名，
从而让上层智能体与流水线无需关心底层是哪种模型，便于在细粒度上随意切换。
"""

import re
from abc import ABC, abstractmethod
from typing import Dict, List, Optional


class BaseLLM(ABC):
    """LLM 后端基类：定义统一的生成接口。"""

    @abstractmethod
    def generate(
        self,
        messages: List[Dict[str, str]],
        max_new_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        do_sample: Optional[bool] = None,
    ) -> str:
        """
        基于消息列表生成文本。
        messages: [{"role": "system"|"user"|"assistant", "content": "..."}, ...]
        """

    def chat(
        self,
        system_prompt: str,
        user_prompt: str,
        max_new_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
    ) -> str:
        """简化接口: system + user 直接生成 assistant 回复。"""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": user_prompt})
        return self.generate(
            messages,
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            top_p=top_p,
        )

    @staticmethod
    def strip_think_tags(text: str) -> str:
        """移除模型推理思考内容（<think>...</think> 或 Thinking Process... 等）。"""
        # 策略1：如果存在 </think>，取其后内容
        think_end = text.find("</think>")
        if think_end != -1:
            return text[think_end + len("</think>"):].strip()

        # 策略2：标准 <think>...</think>
        text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)

        # 策略3：文本以 "Thinking Process:" 或 "Analysis:" 等分析性标题开头
        lines = text.splitlines()
        start_idx = 0
        in_thinking = False
        for i, line in enumerate(lines):
            stripped = line.strip()
            if not stripped:
                continue
            if re.match(r"^(Thinking Process|Analysis|分析过程|思考过程)[：:]", stripped, re.IGNORECASE):
                in_thinking = True
                continue
            if in_thinking:
                has_chinese = bool(re.search(r"[\u4e00-\u9fff]", stripped))
                is_list_item = bool(re.match(r"^(\d+[.、]\s+|[-*]\s+|#+\s+)", stripped))
                is_short = len(stripped) < 20
                if has_chinese and not is_list_item and not is_short:
                    start_idx = i
                    break
        return "\n".join(lines[start_idx:]).strip()
