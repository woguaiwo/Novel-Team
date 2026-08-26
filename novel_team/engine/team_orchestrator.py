"""
团队协调器：管理「设计 / 写作 / 审计」三团队协作的创作流水线。

流程：
  1. 设计团队 -> 顶层设计（世界观/人物/大纲）
  2. 逐章循环（三团队协作 + 回滚派发）:
     设计团队出细纲 -> 写作团队成稿 -> 审计团队审查
       - 通过        -> 定稿
       - 回滚-写作   -> 写作团队修改后重新交给审计团队
       - 回滚-设计   -> 设计团队重新设计，重走 设计→写作→审计
"""

import os
from typing import Dict, List, Optional

from novel_team.engine.cycle import run_team_cycle
from novel_team.engine.llm_factory import LLMFactory
from novel_team.utils.config import load_config
from novel_team.agents import (
    StoryArchitect,
    PlotDesigner,
    LeadWriter,
    StyleEditor,
    ContinuityChecker,
    DialogueSpecialist,
    CharacterDesigner,
    WorldDesigner,
    StoryDesigner,
    OutlineOrchestrator,
    AtmospherePolisher,
    CharacterPolisher,
    PlotPolisher,
)
from novel_team.teams import AuditTeam, DesignTeam, WritingTeam


# 角色名 -> Agent 类。新增职工角色时在此注册即可。
AGENT_REGISTRY = {
    "architect": StoryArchitect,
    "plot_designer": PlotDesigner,
    "writer": LeadWriter,
    "editor": StyleEditor,
    "dialogue_specialist": DialogueSpecialist,
    "continuity_checker": ContinuityChecker,
    "character_designer": CharacterDesigner,
    "world_designer": WorldDesigner,
    "story_designer": StoryDesigner,
    "outline_orchestrator": OutlineOrchestrator,
    "atmosphere_polisher": AtmospherePolisher,
    "character_polisher": CharacterPolisher,
    "plot_polisher": PlotPolisher,
}

# 各团队的默认成员（config 未指定时使用）。新增角色时在此与 config 中同步。
DEFAULT_TEAM_MEMBERS = {
    "design": [
        "character_designer",
        "world_designer",
        "story_designer",
        "outline_orchestrator",
        "plot_designer",
    ],
    "writing": ["writer", "atmosphere_polisher", "character_polisher", "plot_polisher"],
    "audit": ["continuity_checker"],
}

_TEAM_CLASSES = {
    "design": DesignTeam,
    "writing": WritingTeam,
    "audit": AuditTeam,
}


class TeamOrchestrator:
    """
    协调设计 / 写作 / 审计三团队按流水线协作创作小说。
    """

    def __init__(
        self,
        config_path: Optional[str] = None,
        default_backend: Optional[str] = None,
        api_model: Optional[str] = None,
    ):
        self.config = load_config(config_path)
        self.factory = LLMFactory(self.config, default_backend=default_backend)
        self.llm = self.factory.get(model=api_model)

        agent_cfg = self.config.get("agents", {})
        teams_cfg = self.config.get("teams", {})

        def _agent_llm(role: str):
            cfg = agent_cfg.get(role, {}) or {}
            model = api_model if api_model else cfg.get("model")
            return self.factory.get(backend=cfg.get("backend"), model=model)

        def _build_agent(role: str):
            cfg = agent_cfg.get(role, {}) or {}
            kwargs = {k: v for k, v in cfg.items() if k in ("temperature", "max_tokens")}
            return AGENT_REGISTRY[role](_agent_llm(role), **kwargs)

        def _build_team(team_name: str):
            if team_name == "design":
                max_rounds = int(self.config.get("teams", {}).get("discussion", {}).get("max_rounds", 3))
                team = DesignTeam(team_name, max_discussion_rounds=max_rounds)
            else:
                team = _TEAM_CLASSES[team_name](team_name)
            member_list = teams_cfg.get(team_name, {}).get("members") or DEFAULT_TEAM_MEMBERS[team_name]
            for role in member_list:
                team.add_member(role, _build_agent(role))
            return team

        self.design_team = _build_team("design")
        self.writing_team = _build_team("writing")
        self.audit_team = _build_team("audit")

        # 创作产物存储
        self.blueprint: str = ""
        self.chapters: List[Dict] = []

    def _max_iterations(self, key: str, default: int) -> int:
        return int(self.config.get("teams", {}).get(key, default))

    def create_blueprint(
        self,
        title: str,
        genre: str,
        chapters: int,
        words_per_chapter: int,
        extra_requirements: str = "",
        user_input_fn=None,
    ) -> str:
        """第一步：由设计团队群聊讨论 + 流水线，产出完整故事大纲。"""
        self.blueprint = self.design_team.design_novel(
            title=title,
            genre=genre,
            chapters=chapters,
            words_per_chapter=words_per_chapter,
            extra_requirements=extra_requirements,
            user_input_fn=user_input_fn,
        )
        return self.blueprint

    def write_chapter(
        self,
        chapter_number: int,
        previous_text: str = "",
        previous_summary: str = "",
    ) -> Dict:
        """创作单章：运行三团队协作循环（含回滚派发）。"""
        print(f"\n{'=' * 60}")
        print(f"📖 开始创作第 {chapter_number} 章（设计 → 写作 → 审计）")
        print(f"{'=' * 60}")

        prev_summaries = "\n\n".join(
            [f"第 {c['chapter']} 章摘要：{c.get('summary', '')}" for c in self.chapters]
        )

        result = run_team_cycle(
            design_team=self.design_team,
            writing_team=self.writing_team,
            audit_team=self.audit_team,
            chapter_number=chapter_number,
            blueprint=self.blueprint,
            previous_text=previous_text,
            previous_summary=previous_summary,
            prev_summaries=prev_summaries,
            max_design=self._max_iterations("max_design_iterations", 3),
            max_writing=self._max_iterations("max_writing_iterations", 3),
        )

        result["summary"] = self._auto_summary(result["final"])
        self.chapters.append(result)
        return result

    def write_novel(
        self,
        title: str,
        genre: str,
        num_chapters: int = 3,
        words_per_chapter: int = 4000,
        extra_requirements: str = "",
        output_dir: str = "output",
        user_input_fn=None,
    ) -> List[Dict]:
        """完整小说创作入口。"""
        os.makedirs(output_dir, exist_ok=True)

        # 1. 设计团队：群聊讨论 + 流水线 → 完整故事大纲
        if not self.blueprint:
            self.create_blueprint(
                title=title,
                genre=genre,
                chapters=num_chapters,
                words_per_chapter=words_per_chapter,
                extra_requirements=extra_requirements,
                user_input_fn=user_input_fn,
            )
            with open(os.path.join(output_dir, "00_故事大纲.md"), "w", encoding="utf-8") as f:
                f.write(f"# 《{title}》故事大纲\n\n")
                f.write(self.blueprint)

            chat = self.design_team.last_chat
            if chat:
                transcript = self.design_team._render_chat(chat["history"])
                with open(os.path.join(output_dir, "00_讨论记录.md"), "w", encoding="utf-8") as f:
                    f.write(f"# 《{title}》设计团队群聊记录\n\n")
                    f.write(f"> 共 {chat['rounds']} 轮，收敛={'是' if chat['converged'] else '否'}\n\n")
                    f.write(transcript)

        # 2. 逐章：三团队协作循环
        for i in range(1, num_chapters + 1):
            prev_text = ""
            prev_summary = ""
            if self.chapters:
                prev = self.chapters[-1]
                prev_text = prev["final"][-500:] if len(prev["final"]) > 500 else prev["final"]
                prev_summary = prev["summary"]

            pkg = self.write_chapter(
                chapter_number=i,
                previous_text=prev_text,
                previous_summary=prev_summary,
            )

            # 保存本章产物
            with open(os.path.join(output_dir, f"第{i:02d}章_正文.md"), "w", encoding="utf-8") as f:
                f.write(f"# 第{i}章\n\n")
                f.write(pkg["final"])

            with open(os.path.join(output_dir, f"第{i:02d}章_细纲.md"), "w", encoding="utf-8") as f:
                f.write(f"# 第{i}章 细纲（设计团队）\n\n")
                f.write(pkg["outline"])

            if pkg.get("materials"):
                with open(os.path.join(output_dir, f"第{i:02d}章_素材.md"), "w", encoding="utf-8") as f:
                    f.write(f"# 第{i}章 素材（设计团队）\n\n")
                    f.write(pkg["materials"])

            if pkg["review"]:
                with open(os.path.join(output_dir, f"第{i:02d}章_审计报告.md"), "w", encoding="utf-8") as f:
                    f.write(f"# 第{i}章 审计报告（审计团队）\n\n")
                    f.write(pkg["review"])

        print(f"\n✅ 小说创作完成！输出目录: {output_dir}")
        return self.chapters

    @staticmethod
    def _auto_summary(text: str, max_chars: int = 300) -> str:
        """自动生成章节摘要（取前 max_chars 字符并截断到句末）。"""
        snippet = text[:max_chars]
        last_period = max(snippet.rfind("。"), snippet.rfind("！"), snippet.rfind("？"))
        if last_period > 0:
            snippet = snippet[: last_period + 1]
        return snippet
