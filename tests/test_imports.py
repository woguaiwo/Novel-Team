"""
基础导入测试：确保所有模块可以正常导入（不需要加载模型）
"""


def test_import_llm_engine():
    from novel_team.engine.llm_engine import LLMEngine
    assert LLMEngine is not None


def test_import_api_llm():
    from novel_team.engine.api_llm import APILLM
    assert APILLM is not None


def test_import_factory():
    from novel_team.engine.llm_factory import LLMFactory, build_llm
    assert LLMFactory is not None
    assert build_llm is not None


def test_import_teams():
    from novel_team.teams import (
        AuditTeam,
        DesignTeam,
        Team,
        Verdict,
        WritingTeam,
        combine_verdicts,
        parse_verdict,
    )
    assert all([Team, DesignTeam, WritingTeam, AuditTeam, Verdict, combine_verdicts, parse_verdict])


def test_import_cycle():
    from novel_team.engine.cycle import run_team_cycle
    assert run_team_cycle is not None


def test_import_design_agents():
    from novel_team.agents import (
        CharacterDesigner,
        WorldDesigner,
        StoryDesigner,
        OutlineOrchestrator,
    )
    assert all([CharacterDesigner, WorldDesigner, StoryDesigner, OutlineOrchestrator])


def test_import_group_chat():
    from novel_team.teams.group_chat import GroupChat
    assert GroupChat is not None


def test_import_experience():
    from novel_team.utils.experience import experience_for, load_experience_base
    assert experience_for is not None
    assert load_experience_base is not None


def test_import_polishers():
    from novel_team.agents import (
        AtmospherePolisher,
        CharacterPolisher,
        PlotPolisher,
    )
    assert all([AtmospherePolisher, CharacterPolisher, PlotPolisher])


def test_import_orchestrator():
    from novel_team.engine.team_orchestrator import TeamOrchestrator
    assert TeamOrchestrator is not None


def test_import_agents():
    from novel_team.agents import (
        BaseAgent,
        StoryArchitect,
        PlotDesigner,
        LeadWriter,
        StyleEditor,
        ContinuityChecker,
        DialogueSpecialist,
    )
    assert all([
        BaseAgent,
        StoryArchitect,
        PlotDesigner,
        LeadWriter,
        StyleEditor,
        ContinuityChecker,
        DialogueSpecialist,
    ])


def test_import_prompts():
    from novel_team.prompts.templates import AgentPrompts
    assert hasattr(AgentPrompts, "ARCHITECT")
    assert hasattr(AgentPrompts, "LEAD_WRITER")
