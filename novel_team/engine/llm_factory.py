"""
LLM 后端工厂：根据配置构建并缓存后端实例，支持细粒度切换。

- 默认后端由 config.backend.default 决定（local / api）。
- 每个智能体可通过 agents.<角色>.backend 覆盖默认后端；
  通过 agents.<角色>.model 覆盖 API 模型 ID。
- 本地模型实例会被缓存复用，避免重复加载显存。
"""

from typing import Optional

from novel_team.engine.api_llm import APILLM
from novel_team.utils.config import load_config


class LLMFactory:
    """按 (backend, model) 缓存后端实例。"""

    def __init__(self, config: dict, default_backend: Optional[str] = None):
        self.config = config
        backend_cfg = config.get("backend", {}) or {}
        self.default_backend = default_backend or backend_cfg.get("default", "local")
        self.api_cfg = backend_cfg.get("api", {}) or {}
        self._cache = {}

    def get(self, backend: Optional[str] = None, model: Optional[str] = None):
        """返回指定（或默认）后端实例。backend 取值: 'local' / 'api'。"""
        backend = backend or self.default_backend

        if backend == "api":
            key = ("api", model or self.api_cfg.get("model"))
            if key not in self._cache:
                gen_cfg = self.config.get("generation", {}) or {}
                self._cache[key] = APILLM(
                    base_url=self.api_cfg.get("base_url", ""),
                    api_key=self.api_cfg.get("api_key", ""),
                    model=model or self.api_cfg.get("model", ""),
                    timeout=self.api_cfg.get("timeout", 300),
                    enable_thinking=self.api_cfg.get("enable_thinking", False),
                    default_temperature=gen_cfg.get("default_temperature", 0.75),
                    default_top_p=gen_cfg.get("default_top_p", 0.9),
                    default_max_tokens=gen_cfg.get("default_max_new_tokens", 2048),
                    extra_params=self.api_cfg.get("extra_params"),
                )
            return self._cache[key]

        # 本地后端：懒加载，保证 API-only 环境无需安装 torch/transformers
        if "local" not in self._cache:
            from novel_team.engine.llm_engine import LLMEngine
            self._cache["local"] = LLMEngine(config=self.config)
        return self._cache["local"]


def build_llm(
    config_path: Optional[str] = None,
    backend: Optional[str] = None,
    model: Optional[str] = None,
):
    """便捷函数：加载配置并构建默认（或指定）后端。"""
    config = load_config(config_path)
    return LLMFactory(config, default_backend=backend).get(model=model)
