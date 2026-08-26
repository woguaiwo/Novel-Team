"""
设计团队群聊与流水线的单元测试（用假智能体，不发起真实请求）。
"""

from novel_team.teams.group_chat import GroupChat
from novel_team.teams.design_team import DesignTeam


class FakeAgent:
    """假智能体：可脚本化 ask / run 返回值。"""

    def __init__(self, name, ask_replies, run_result=""):
        self.name = name
        self.system_prompt = ""
        self.ask_replies = list(ask_replies)
        self.run_result = run_result
        self.asked = []
        self.run_calls = []

    def ask(self, user_prompt):
        self.asked.append(user_prompt)
        return self.ask_replies.pop(0) if len(self.ask_replies) > 1 else self.ask_replies[0]

    def run(self, *args, **kwargs):
        self.run_calls.append(kwargs)
        return self.run_result


def _make_chat(host_replies, max_rounds=3):
    char = FakeAgent("角色设计师", ["角色提问与注意事项"])
    world = FakeAgent("世界设计师", ["世界提问与注意事项"])
    story = FakeAgent("故事设计师", ["故事提问与注意事项"])
    host = FakeAgent("大纲编排师", host_replies)
    chat = GroupChat(
        participants=[("character_designer", char), ("world_designer", world), ("story_designer", story)],
        facilitator=("outline_orchestrator", host),
        max_rounds=max_rounds,
    )
    return chat


def test_group_chat_converges_first_round():
    chat = _make_chat(["小结……【讨论收敛】"])
    result = chat.run(initial_context="需求")
    assert result["converged"] is True
    assert result["rounds"] == 1
    # 用户 + 角色/世界/故事 + 主持人 = 5 条
    assert len(result["history"]) == 5


def test_group_chat_continue_then_converge():
    chat = _make_chat(["小结……【继续讨论】", "小结……【讨论收敛】"])
    result = chat.run(initial_context="需求")
    assert result["converged"] is True
    assert result["rounds"] == 2


def test_group_chat_max_rounds():
    chat = _make_chat(["小结……【继续讨论】"], max_rounds=2)
    result = chat.run(initial_context="需求")
    assert result["converged"] is False
    assert result["rounds"] == 2


def test_group_chat_user_insert():
    chat = _make_chat(["小结……【继续讨论】", "小结……【讨论收敛】"])
    inserted = []

    def user_fn(round_no):
        inserted.append(round_no)
        return "用户插入意见" if round_no == 1 else None

    result = chat.run(initial_context="需求", user_input_fn=user_fn)
    assert inserted == [1]
    contents = [e["content"] for e in result["history"]]
    assert "用户插入意见" in contents


class FakeDesigner(FakeAgent):
    def merge(self, a, b):
        return "合并后大纲"


def test_design_team_design_novel_pipeline():
    team = DesignTeam(max_discussion_rounds=1)
    team.add_member("character_designer", FakeDesigner("角色设计师", ["讨论"], "角色设定A"))
    team.add_member("world_designer", FakeDesigner("世界设计师", ["讨论"], "世界观B"))
    team.add_member("story_designer", FakeDesigner("故事设计师", ["讨论"], "故事设计C"))
    team.add_member("outline_orchestrator", FakeDesigner("大纲编排师", ["小结【讨论收敛】"], "大纲D"))

    blueprint = team.design_novel(title="T", genre="G", chapters=5, words_per_chapter=4000)

    assert "角色设定A" in blueprint
    assert "世界观B" in blueprint
    assert "故事设计C" in blueprint
    assert "合并后大纲" in blueprint
    assert team.last_chat is not None
    assert team.last_chat["converged"] is True
