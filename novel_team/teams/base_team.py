"""
团队基类：一组智能体职工角色的容器。

每个团队持有多个职工角色（BaseAgent），按角色名（role）访问。
新增职工角色时，只需实例化对应 Agent 并调用 add_member 注册即可，
团队的编排逻辑无需改动。
"""

from typing import Dict, List

from novel_team.agents.base_agent import BaseAgent


class Team:
    """团队基类：持有多个智能体职工角色。"""

    def __init__(self, name: str):
        self.name = name
        self.members: Dict[str, BaseAgent] = {}

    def add_member(self, role: str, agent: BaseAgent) -> "Team":
        """注册一名职工角色。扩展团队时调用此方法即可。"""
        self.members[role] = agent
        return self

    def member(self, role: str) -> BaseAgent:
        """按角色名获取职工。"""
        return self.members[role]

    def has(self, role: str) -> bool:
        """判断团队是否包含某角色。"""
        return role in self.members

    def roles(self) -> List[str]:
        """返回所有角色名。"""
        return list(self.members.keys())

    def __repr__(self):
        return f"<{self.__class__.__name__} name='{self.name}' members={self.roles()}>"
