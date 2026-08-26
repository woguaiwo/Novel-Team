"""
经验库加载与注入的单元测试。
"""

from novel_team.utils.experience import experience_for, load_experience_base
from novel_team.agents.base_agent import BaseAgent


def test_load_experience_base():
    base = load_experience_base()
    assert "_global" in base
    assert "作家" in base
    assert "氛围润色师" in base
    assert "人物润色师" in base
    assert "情节润色师" in base


def test_experience_for_global_and_role():
    text = experience_for("氛围润色师")
    assert "读者喜欢剧情" in text          # 全局经验
    assert "氛围润色务必克制" in text       # 角色专属经验


def test_experience_for_unknown_agent_returns_global():
    text = experience_for("某个不存在的角色")
    assert "读者喜欢剧情" in text


class _FakeLLM:
    def __init__(self):
        self.captured_system = None

    def chat(self, system_prompt, user_prompt, **kwargs):
        self.captured_system = system_prompt
        return "ok"


class _DummyAgent(BaseAgent):
    def run(self, **kwargs):
        return ""


def test_experience_injected_into_system_prompt():
    llm = _FakeLLM()
    agent = _DummyAgent(llm=llm, name="人物润色师", system_prompt="人设")
    agent.ask("任务")
    assert "【经验库 · 必须遵守】" in llm.captured_system
    assert "人物润色务必克制" in llm.captured_system
    assert "读者喜欢剧情" in llm.captured_system


def test_no_experience_file_still_works():
    # 经验库为空/缺失时，ask 应保持原样（不报错）
    llm = _FakeLLM()
    agent = _DummyAgent(llm=llm, name="无关角色", system_prompt="人设")
    agent.ask("任务")
    assert llm.captured_system.startswith("人设")
