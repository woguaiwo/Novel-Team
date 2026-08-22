"""
配置加载器单元测试（含 secrets 合并）。
"""

import os
import tempfile

import yaml

from novel_team.utils.config import _deep_merge, load_config


def test_deep_merge():
    base = {"backend": {"api": {"base_url": "https://x", "model": "m"}}}
    override = {"backend": {"api": {"api_key": "k"}}}
    _deep_merge(base, override)
    assert base["backend"]["api"]["api_key"] == "k"
    assert base["backend"]["api"]["base_url"] == "https://x"


def test_load_config_merges_secrets():
    with tempfile.TemporaryDirectory() as d:
        cfg = os.path.join(d, "novel_config.yaml")
        sec = os.path.join(d, "secrets.yaml")
        with open(cfg, "w", encoding="utf-8") as f:
            yaml.safe_dump(
                {"backend": {"api": {"base_url": "https://x"}}, "model": {"path": "p"}},
                f,
            )
        with open(sec, "w", encoding="utf-8") as f:
            yaml.safe_dump({"backend": {"api": {"api_key": "secret123"}}}, f)

        config = load_config(cfg)
        assert config["backend"]["api"]["api_key"] == "secret123"
        assert config["backend"]["api"]["base_url"] == "https://x"


def test_load_config_without_secrets():
    with tempfile.TemporaryDirectory() as d:
        cfg = os.path.join(d, "novel_config.yaml")
        with open(cfg, "w", encoding="utf-8") as f:
            yaml.safe_dump({"a": 1}, f)

        config = load_config(cfg)  # secrets.yaml 不存在，应静默跳过
        assert config["a"] == 1
