"""
团队层抽象：设计团队 / 写作团队 / 审计团队。

每个团队持有多个智能体职工角色，新增角色时：
  1. 在 novel_team/agents/ 下实现 Agent 类；
  2. 在 team_orchestrator.AGENT_REGISTRY 中注册；
  3. 在 config 的 teams.<team>.members 中加入角色名即可。
"""

from .base_team import Team
from .design_team import DesignTeam
from .writing_team import WritingTeam
from .audit_team import AuditTeam
from .verdicts import AuditResult, Verdict, combine_verdicts, parse_verdict, verdict_label

__all__ = [
    "Team",
    "DesignTeam",
    "WritingTeam",
    "AuditTeam",
    "AuditResult",
    "Verdict",
    "combine_verdicts",
    "parse_verdict",
    "verdict_label",
]
