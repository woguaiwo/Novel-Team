"""
OpenAI 兼容 API 后端。

适配任何提供 /v1/chat/completions 的 OpenAI 兼容服务（如 tokenriver 等中转服务），
也可以直接对接 OpenAI / 各类自建网关。
"""

from typing import Dict, List, Optional

import requests

from novel_team.engine.base_llm import BaseLLM


class APILLM(BaseLLM):
    """通过 OpenAI 兼容的 chat/completions 接口调用云端模型。"""

    def __init__(
        self,
        base_url: str,
        api_key: str,
        model: str,
        timeout: float = 300.0,
        enable_thinking: bool = False,
        default_temperature: float = 0.75,
        default_top_p: float = 0.9,
        default_max_tokens: int = 2048,
        extra_params: Optional[dict] = None,
    ):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self.enable_thinking = enable_thinking
        self.default_temperature = default_temperature
        self.default_top_p = default_top_p
        self.default_max_tokens = default_max_tokens
        self.extra_params = extra_params or {}

    def generate(
        self,
        messages: List[Dict[str, str]],
        max_new_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        do_sample: Optional[bool] = None,
    ) -> str:
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "max_tokens": max_new_tokens or self.default_max_tokens,
            "temperature": temperature if temperature is not None else self.default_temperature,
            "top_p": top_p if top_p is not None else self.default_top_p,
        }

        # 思考模式（CoT）：默认开启，需放在请求体顶层才生效（tokenriver）
        payload["enable_thinking"] = bool(self.enable_thinking)

        # do_sample=False 等价于贪婪采样：temperature=0
        if do_sample is False:
            payload["temperature"] = 0.0

        payload.update(self.extra_params)

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        resp = requests.post(
            f"{self.base_url}/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=self.timeout,
        )
        resp.raise_for_status()
        data = resp.json()

        # 只取最终正文，忽略 reasoning_content（思考内容）
        content = (data["choices"][0]["message"].get("content") or "").strip()
        return self.strip_think_tags(content)
