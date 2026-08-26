#!/usr/bin/env python3
"""
仅运行设计团队：群聊讨论 + 流水线，产出完整故事大纲（不含写作/审计）。

用法:
    python scripts/generate_outline.py --title "..." --genre "..." --chapters 5
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Windows GBK 控制台兜底：强制 UTF-8 输出，避免 emoji 报错
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from novel_team.engine.team_orchestrator import TeamOrchestrator


def main():
    parser = argparse.ArgumentParser(description="设计团队：群聊讨论 + 流水线 → 故事大纲")
    parser.add_argument("--title", type=str, default="星辰归途", help="小说标题")
    parser.add_argument("--genre", type=str, default="科幻冒险", help="题材类型")
    parser.add_argument("--chapters", type=int, default=5, help="章节数")
    parser.add_argument("--words", type=int, default=4000, help="每章目标字数")
    parser.add_argument("--output", type=str, default="output", help="输出目录")
    parser.add_argument("--config", type=str, default=None, help="配置文件路径")
    parser.add_argument("--backend", type=str, default=None, choices=["local", "api"], help="覆盖默认后端")
    parser.add_argument("--api-model", type=str, default=None, help="覆盖 API 模型 ID")
    parser.add_argument("--extra", type=str, default="", help="额外创作要求")
    parser.add_argument("--interactive", action="store_true", help="群聊期间允许用户插入发言")
    args = parser.parse_args()

    orchestrator = TeamOrchestrator(
        config_path=args.config,
        default_backend=args.backend,
        api_model=args.api_model,
    )

    def _user_input_fn(round_no: int):
        msg = input(f"\n[第 {round_no} 轮讨论结束] 你想插入什么意见？（直接回车跳过）: ").strip()
        return msg or None

    blueprint = orchestrator.create_blueprint(
        title=args.title,
        genre=args.genre,
        chapters=args.chapters,
        words_per_chapter=args.words,
        extra_requirements=args.extra,
        user_input_fn=_user_input_fn if args.interactive else None,
    )

    os.makedirs(args.output, exist_ok=True)
    with open(os.path.join(args.output, "00_故事大纲.md"), "w", encoding="utf-8") as f:
        f.write(f"# 《{args.title}》故事大纲\n\n")
        f.write(blueprint)

    chat = orchestrator.design_team.last_chat
    if chat:
        transcript = orchestrator.design_team._render_chat(chat["history"])
        with open(os.path.join(args.output, "00_讨论记录.md"), "w", encoding="utf-8") as f:
            f.write(f"# 《{args.title}》设计团队群聊记录\n\n")
            f.write(f"> 共 {chat['rounds']} 轮，收敛={'是' if chat['converged'] else '否'}\n\n")
            f.write(transcript)

    print(f"\n✅ 故事大纲已保存到 {os.path.join(args.output, '00_故事大纲.md')}")
    print(f"📜 群聊记录已保存到 {os.path.join(args.output, '00_讨论记录.md')}")


if __name__ == "__main__":
    main()
