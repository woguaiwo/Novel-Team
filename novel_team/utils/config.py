"""
集中式配置加载器。

负责读取主配置文件，并合并可选的 secrets 文件（存放 api_key 等敏感信息）。
secrets 文件默认位于 config/secrets.yaml，已被 .gitignore 忽略，请勿提交。
"""

import os
from typing import Optional

import yaml


def _deep_merge(base: dict, override: dict) -> dict:
    """递归合并 override 到 base（原地修改并返回 base）。"""
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            _deep_merge(base[key], value)
        else:
            base[key] = value
    return base


def default_config_path() -> str:
    """返回默认主配置文件路径。"""
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    return os.path.join(base_dir, "config", "novel_config.yaml")


def load_config(
    config_path: Optional[str] = None,
    secrets_path: Optional[str] = None,
) -> dict:
    """
    加载主配置，并合并可选的 secrets 文件。

    secrets 文件不存在时静默跳过（不报错），因此未配置密钥也能正常加载。
    """
    if config_path is None:
        config_path = default_config_path()
    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f) or {}

    if secrets_path is None:
        secrets_path = os.path.join(os.path.dirname(config_path), "secrets.yaml")
    if os.path.exists(secrets_path):
        with open(secrets_path, "r", encoding="utf-8") as f:
            secrets = yaml.safe_load(f) or {}
        _deep_merge(config, secrets)
    return config
