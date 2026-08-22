"""
API 后端单元测试（不发起真实网络请求）。
"""

from unittest.mock import patch

from novel_team.engine.api_llm import APILLM


def _make_llm(**kwargs):
    defaults = dict(base_url="https://api.example.com", api_key="sk-test", model="test-model")
    defaults.update(kwargs)
    return APILLM(**defaults)


def test_generate_basic():
    llm = _make_llm()
    fake_resp = {"choices": [{"message": {"role": "assistant", "content": "  你好，世界  "}}]}
    with patch("novel_team.engine.api_llm.requests.post") as post:
        post.return_value.raise_for_status = lambda: None
        post.return_value.json.return_value = fake_resp

        out = llm.chat(system_prompt="", user_prompt="hi")

    assert out == "你好，世界"
    args, kwargs = post.call_args
    assert kwargs["json"]["model"] == "test-model"
    assert kwargs["json"]["enable_thinking"] is False
    assert kwargs["json"]["stream"] is False
    assert kwargs["headers"]["Authorization"] == "Bearer sk-test"
    assert args[0].endswith("/v1/chat/completions")


def test_generate_strips_thinking_tags():
    llm = _make_llm()
    fake_resp = {"choices": [{"message": {"role": "assistant", "content": "<think>...</think>正文内容"}}]}
    with patch("novel_team.engine.api_llm.requests.post") as post:
        post.return_value.raise_for_status = lambda: None
        post.return_value.json.return_value = fake_resp
        out = llm.generate([{"role": "user", "content": "hi"}])
    assert out == "正文内容"


def test_generate_do_sample_false_sets_zero_temperature():
    llm = _make_llm()
    fake_resp = {"choices": [{"message": {"role": "assistant", "content": "ok"}}]}
    with patch("novel_team.engine.api_llm.requests.post") as post:
        post.return_value.raise_for_status = lambda: None
        post.return_value.json.return_value = fake_resp
        llm.generate([{"role": "user", "content": "hi"}], do_sample=False)
    assert post.call_args.kwargs["json"]["temperature"] == 0.0


def test_generate_enable_thinking_true():
    llm = _make_llm(enable_thinking=True)
    fake_resp = {"choices": [{"message": {"role": "assistant", "content": "ok"}}]}
    with patch("novel_team.engine.api_llm.requests.post") as post:
        post.return_value.raise_for_status = lambda: None
        post.return_value.json.return_value = fake_resp
        llm.generate([{"role": "user", "content": "hi"}])
    assert post.call_args.kwargs["json"]["enable_thinking"] is True


def test_generate_ignores_reasoning_content():
    # 思考内容放在 reasoning_content，不写入最终输出
    llm = _make_llm(enable_thinking=True)
    fake_resp = {
        "choices": [{
            "message": {
                "role": "assistant",
                "content": "最终正文",
                "reasoning_content": "这是思考过程，不应出现",
            }
        }]
    }
    with patch("novel_team.engine.api_llm.requests.post") as post:
        post.return_value.raise_for_status = lambda: None
        post.return_value.json.return_value = fake_resp
        out = llm.generate([{"role": "user", "content": "hi"}])
    assert out == "最终正文"
    assert "思考过程" not in out
