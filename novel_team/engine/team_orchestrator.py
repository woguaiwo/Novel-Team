"""
团队协调器: 管理多智能体协作的创作流水线
"""

import os
from typing import List, Dict, Optional
from novel_team.engine.llm_factory import LLMFactory
from novel_team.utils.config import load_config
from novel_team.agents import (
    StoryArchitect,
    PlotDesigner,
    LeadWriter,
    StyleEditor,
    ContinuityChecker,
    DialogueSpecialist,
)


class TeamOrchestrator:
    """
    协调各智能体按流水线方式协作创作小说。
    默认流程：
      1. 故事架构师 -> 顶层设计
      2. 循环每章:
         a. 情节设计师 -> 本章细纲
         b. 主笔作者   -> 初稿
         c. 文风编辑   -> 润色稿（可选）
         d. 对话专家   -> 对白优化稿（可选）
         e. 逻辑审查员 -> 审查报告
         f. 若审查不通过，反馈修改；否则定稿
    """

    def __init__(
        self,
        config_path: Optional[str] = None,
        default_backend: Optional[str] = None,
        api_model: Optional[str] = None,
    ):
        self.config = self._load_config(config_path)
        self.factory = LLMFactory(self.config, default_backend=default_backend)
        self.llm = self.factory.get(model=api_model)

        # 初始化各智能体
        agent_cfg = self.config.get("agents", {})

        def _agent_llm(name: str):
            """根据该角色配置决定后端与模型，实现细粒度切换。"""
            cfg = agent_cfg.get(name, {}) or {}
            model = api_model if api_model else cfg.get("model")
            return self.factory.get(backend=cfg.get("backend"), model=model)

        self.architect = StoryArchitect(
            _agent_llm("architect"),
            **{k: v for k, v in agent_cfg.get("architect", {}).items() if k in ("temperature", "max_tokens")}
        )
        self.plot_designer = PlotDesigner(
            _agent_llm("plot_designer"),
            **{k: v for k, v in agent_cfg.get("plot_designer", {}).items() if k in ("temperature", "max_tokens")}
        )
        self.writer = LeadWriter(
            _agent_llm("writer"),
            **{k: v for k, v in agent_cfg.get("writer", {}).items() if k in ("temperature", "max_tokens")}
        )
        self.editor = StyleEditor(
            _agent_llm("editor"),
            **{k: v for k, v in agent_cfg.get("editor", {}).items() if k in ("temperature", "max_tokens")}
        )
        self.continuity_checker = ContinuityChecker(
            _agent_llm("continuity_checker"),
            **{k: v for k, v in agent_cfg.get("continuity_checker", {}).items() if k in ("temperature", "max_tokens")}
        )
        self.dialogue_specialist = DialogueSpecialist(
            _agent_llm("dialogue_specialist"),
            **{k: v for k, v in agent_cfg.get("dialogue_specialist", {}).items() if k in ("temperature", "max_tokens")}
        )

        # 创作产物存储
        self.blueprint: str = ""
        self.chapters: List[Dict[str, str]] = []

    def _load_config(self, config_path: Optional[str]) -> dict:
        return load_config(config_path)

    def create_blueprint(
        self,
        title: str,
        genre: str,
        chapters: int,
        words_per_chapter: int,
        extra_requirements: str = "",
    ) -> str:
        """第一步：由故事架构师生成顶层设计。"""
        self.blueprint = self.architect.run(
            title=title,
            genre=genre,
            chapters=chapters,
            words_per_chapter=words_per_chapter,
            extra_requirements=extra_requirements,
        )
        return self.blueprint

    def write_chapter(
        self,
        chapter_number: int,
        previous_text: str = "",
        previous_summary: str = "",
        enable_editor: bool = True,
        enable_dialogue_opt: bool = True,
        enable_continuity_check: bool = True,
    ) -> Dict[str, str]:
        """
        创作单章的完整流水线。

        Returns:
            dict 包含 outline, draft, edited, dialogue_opt, review, final
        """
        print(f"\n{'='*60}")
        print(f"📖 开始创作第 {chapter_number} 章")
        print(f"{'='*60}")

        # a. 情节设计
        outline = self.plot_designer.run(
            chapter_number=chapter_number,
            story_blueprint=self.blueprint,
            previous_summary=previous_summary,
        )

        # b. 主笔撰写
        draft = self.writer.run(
            chapter_number=chapter_number,
            story_blueprint=self.blueprint,
            chapter_outline=outline,
            previous_text=previous_text,
        )

        current_text = draft

        # c. 文风润色
        if enable_editor:
            current_text = self.editor.run(chapter_text=current_text)

        # d. 对白优化
        if enable_dialogue_opt:
            current_text = self.dialogue_specialist.run(chapter_text=current_text)

        # e. 逻辑审查
        review = ""
        if enable_continuity_check:
            prev_summaries = "\n\n".join(
                [f"第 {c['chapter']} 章摘要：{c.get('summary', '')}" for c in self.chapters]
            )
            review = self.continuity_checker.run(
                chapter_number=chapter_number,
                story_blueprint=self.blueprint,
                chapter_text=current_text,
                previous_summaries=prev_summaries,
            )
            # 简单判断：若审查报告中出现"需修改"，则让主笔重写一次
            if "需修改" in review:
                print(f"⚠️ 第 {chapter_number} 章审查未通过，正在进行修改...")
                current_text = self.writer.run(
                    chapter_number=chapter_number,
                    story_blueprint=self.blueprint,
                    chapter_outline=outline,
                    previous_text=previous_text,
                    continuity_notes=review,
                )
                # 再次润色和对白优化
                if enable_editor:
                    current_text = self.editor.run(chapter_text=current_text)
                if enable_dialogue_opt:
                    current_text = self.dialogue_specialist.run(chapter_text=current_text)

        chapter_package = {
            "chapter": chapter_number,
            "outline": outline,
            "draft": draft,
            "edited": current_text if enable_editor else "",
            "dialogue_opt": current_text if enable_dialogue_opt else "",
            "review": review,
            "final": current_text,
            "summary": self._auto_summary(current_text),
        }
        self.chapters.append(chapter_package)
        return chapter_package

    def write_novel(
        self,
        title: str,
        genre: str,
        num_chapters: int = 3,
        words_per_chapter: int = 4000,
        extra_requirements: str = "",
        output_dir: str = "output",
    ) -> List[Dict[str, str]]:
        """
        完整小说创作入口。
        """
        os.makedirs(output_dir, exist_ok=True)

        # 1. 顶层设计
        if not self.blueprint:
            self.create_blueprint(
                title=title,
                genre=genre,
                chapters=num_chapters,
                words_per_chapter=words_per_chapter,
                extra_requirements=extra_requirements,
            )
            # 保存顶层设计
            with open(os.path.join(output_dir, "00_顶层设计.md"), "w", encoding="utf-8") as f:
                f.write(f"# 《{title}》顶层设计\n\n")
                f.write(self.blueprint)

        # 2. 逐章创作
        for i in range(1, num_chapters + 1):
            prev_text = ""
            prev_summary = ""
            if self.chapters:
                prev = self.chapters[-1]
                # 取前章最后 500 字符作为衔接
                prev_text = prev["final"][-500:] if len(prev["final"]) > 500 else prev["final"]
                prev_summary = prev["summary"]

            pkg = self.write_chapter(
                chapter_number=i,
                previous_text=prev_text,
                previous_summary=prev_summary,
            )

            # 保存本章
            with open(
                os.path.join(output_dir, f"第{i:02d}章_正文.md"),
                "w",
                encoding="utf-8",
            ) as f:
                f.write(f"# 第{i}章\n\n")
                f.write(pkg["final"])

            with open(
                os.path.join(output_dir, f"第{i:02d}章_细纲.md"),
                "w",
                encoding="utf-8",
            ) as f:
                f.write(f"# 第{i}章 细纲\n\n")
                f.write(pkg["outline"])

            if pkg["review"]:
                with open(
                    os.path.join(output_dir, f"第{i:02d}章_审查报告.md"),
                    "w",
                    encoding="utf-8",
                ) as f:
                    f.write(f"# 第{i}章 逻辑审查报告\n\n")
                    f.write(pkg["review"])

        print(f"\n✅ 小说创作完成！输出目录: {output_dir}")
        return self.chapters

    def _auto_summary(self, text: str, max_chars: int = 300) -> str:
        """自动生成章节摘要（取前 max_chars 字符并截断到句末）。"""
        snippet = text[:max_chars]
        # 截断到最近的句号
        last_period = max(snippet.rfind("。"), snippet.rfind("！"), snippet.rfind("？"))
        if last_period > 0:
            snippet = snippet[: last_period + 1]
        return snippet
