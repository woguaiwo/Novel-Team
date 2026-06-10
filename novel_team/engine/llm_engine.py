"""
LLM引擎: 负责加载本地模型并提供统一的文本生成接口
"""

import os
import yaml
import torch
from typing import List, Dict, Optional, Union
from transformers import AutoTokenizer, AutoModelForCausalLM


class LLMEngine:
    """
    封装本地大语言模型的加载与推理。
    支持通过 chat_template 进行多轮对话生成。
    """

    def __init__(self, config_path: Optional[str] = None):
        self.config = self._load_config(config_path)
        self.model_path = self.config["model"]["path"]
        self.torch_dtype = getattr(torch, self.config["model"].get("torch_dtype", "bfloat16"))
        self.device_map = self.config["model"].get("device_map", "auto")
        self.trust_remote_code = self.config["model"].get("trust_remote_code", True)

        self.tokenizer: Optional[AutoTokenizer] = None
        self.model: Optional[AutoModelForCausalLM] = None
        self._load_model()

    def _load_config(self, config_path: Optional[str]) -> dict:
        if config_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            config_path = os.path.join(base_dir, "config", "novel_config.yaml")
        with open(config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)

    def _load_model(self):
        print(f"[LLMEngine] 正在加载 Tokenizer: {self.model_path}")
        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_path,
            trust_remote_code=self.trust_remote_code,
        )
        # 确保 pad_token 存在
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        print(f"[LLMEngine] 正在加载模型 (dtype={self.torch_dtype}, device_map={self.device_map})...")
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_path,
            dtype=self.torch_dtype,
            device_map=self.device_map,
            trust_remote_code=self.trust_remote_code,
        )
        self.model.eval()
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
        gen_cfg = self.config.get("generation", {})
        max_new_tokens = max_new_tokens or gen_cfg.get("default_max_new_tokens", 2048)
        temperature = temperature if temperature is not None else gen_cfg.get("default_temperature", 0.7)
        top_p = top_p if top_p is not None else gen_cfg.get("default_top_p", 0.9)
        do_sample = do_sample if do_sample is not None else gen_cfg.get("default_do_sample", True)

        # 应用 chat template
        prompt = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
        )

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
        # 过滤模型自带的 thinking / reasoning 内容（如 <think>...</think>）
        response = self._strip_think_tags(response)
        return response

    @staticmethod
    def _strip_think_tags(text: str) -> str:
        """移除 <think>...</think> 及其内部内容。"""
        import re
        # 处理可能嵌套或不完整的标签
        text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
        # 清理残留标签
        text = re.sub(r"</?think>", "", text)
        return text.strip()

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
