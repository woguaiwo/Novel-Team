"""
LLM 引擎（本地模型后端）: 基于 transformers 加载本地模型并提供统一的文本生成接口。

注意：torch / transformers 采用延迟导入，仅在使用本地后端时才会加载，
因此纯 API 模式下无需安装这些重型依赖。
"""

from typing import Dict, List, Optional

from novel_team.engine.base_llm import BaseLLM
from novel_team.utils.config import load_config


class LLMEngine(BaseLLM):
    """
    封装本地大语言模型的加载与推理。
    支持通过 chat_template 进行多轮对话生成。
    可选 torch.compile 加速。
    """

    def __init__(self, config_path: Optional[str] = None, config: Optional[dict] = None):
        self.config = config if config is not None else self._load_config(config_path)

        model_cfg = self.config.get("model", {})
        self.model_path = model_cfg["path"]
        self.torch_dtype_str = model_cfg.get("torch_dtype", "bfloat16")
        self.device_map = model_cfg.get("device_map", "auto")
        self.trust_remote_code = model_cfg.get("trust_remote_code", True)
        self.enable_thinking = model_cfg.get("enable_thinking", False)
        self.use_compile = model_cfg.get("use_torch_compile", False)
        self.compile_mode = model_cfg.get("torch_compile_mode", "max-autotune")

        self.tokenizer = None
        self.model = None
        self._load_model()

    def _load_config(self, config_path: Optional[str]) -> dict:
        return load_config(config_path)

    def _load_model(self):
        # 延迟导入，避免纯 API 模式加载 torch/transformers
        import torch
        from transformers import AutoTokenizer, AutoModelForCausalLM

        print(f"[LLMEngine] 正在加载 Tokenizer: {self.model_path}")
        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_path,
            trust_remote_code=self.trust_remote_code,
        )
        # 确保 pad_token 存在
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        torch_dtype = getattr(torch, self.torch_dtype_str)
        print(f"[LLMEngine] 正在加载模型 (dtype={self.torch_dtype_str}, device_map={self.device_map})...")
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_path,
            dtype=torch_dtype,
            device_map=self.device_map,
            trust_remote_code=self.trust_remote_code,
        )
        self.model.eval()

        if self.use_compile:
            print(f"[LLMEngine] 启用 torch.compile (mode={self.compile_mode})...")
            self.model = torch.compile(self.model, mode=self.compile_mode)
            print("[LLMEngine] torch.compile 编译完成（首次生成可能较慢）。")

        print("[LLMEngine] 模型加载完成!")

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
        messages 格式: [{"role": "system"|"user"|"assistant", "content": "..."}, ...]
        """
        import torch

        gen_cfg = self.config.get("generation", {})
        max_new_tokens = max_new_tokens or gen_cfg.get("default_max_new_tokens", 2048)
        temperature = temperature if temperature is not None else gen_cfg.get("default_temperature", 0.7)
        top_p = top_p if top_p is not None else gen_cfg.get("default_top_p", 0.9)
        do_sample = do_sample if do_sample is not None else gen_cfg.get("default_do_sample", True)

        # 应用 chat template，关闭 thinking 模式（Qwen3.5 支持）
        apply_kwargs = {
            "tokenize": False,
            "add_generation_prompt": True,
        }
        if not self.enable_thinking:
            apply_kwargs["enable_thinking"] = False

        try:
            prompt = self.tokenizer.apply_chat_template(messages, **apply_kwargs)
        except TypeError:
            # 若 tokenizer 不支持 enable_thinking 参数则回退
            apply_kwargs.pop("enable_thinking", None)
            prompt = self.tokenizer.apply_chat_template(messages, **apply_kwargs)

        inputs = self.tokenizer(prompt, return_tensors="pt", padding=True).to(self.model.device)

        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                top_p=top_p,
                do_sample=do_sample,
                pad_token_id=self.tokenizer.pad_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
            )

        # 解码新生成的部分
        input_len = inputs.input_ids.shape[1]
        new_tokens = outputs[0][input_len:]
        response = self.tokenizer.decode(new_tokens, skip_special_tokens=True)
        response = response.strip()
        # 兜底过滤：移除残留的 thinking 内容
        return self.strip_think_tags(response)
