#!/usr/bin/env python3
"""
Novel-Team 小说生成主脚本
==========================
用法:
    python scripts/generate_novel.py
    python scripts/generate_novel.py --title "我的小说" --genre "悬疑" --chapters 5
"""

import argparse
import sys
import os

# 将项目根目录加入路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Windows GBK 控制台兜底：强制 UTF-8 输出，避免 emoji 报错
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from novel_team.engine.team_orchestrator import TeamOrchestrator


def main():
    parser = argparse.ArgumentParser(description="AI智能体协作小说生成工具")
    parser.add_argument("--title", type=str, default="星辰归途", help="小说标题")
    parser.add_argument("--genre", type=str, default="科幻冒险", help="题材类型")
    parser.add_argument("--chapters", type=int, default=3, help="章节数")
    parser.add_argument("--words", type=int, default=4000, help="每章目标字数")
    parser.add_argument("--output", type=str, default="output", help="输出目录")
    parser.add_argument("--config", type=str, default=None, help="配置文件路径")
    parser.add_argument(
        "--backend",
        type=str,
        default=None,
        choices=["local", "api"],
        help="覆盖默认后端（local=本地模型，api=OpenAI兼容接口）",
    )
    parser.add_argument(
        "--api-model",
        type=str,
        default=None,
        help="覆盖 API 模型 ID（例如 qwen3.7-flash）",
    )
    parser.add_argument(
        "--extra",
        type=str,
        default="",
        help="额外创作要求，例如：主角是女性；包含时间旅行元素；风格偏向硬科幻等。",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="设计团队群聊期间允许你在每轮之间插入发言（交互式）",
    )

    args = parser.parse_args()

    print("🚀 Novel-Team 智能体小说创作系统启动")
    print(f"   标题: 《{args.title}》")
    print(f"   题材: {args.genre}")
    print(f"   章节数: {args.chapters}")
    print(f"   每章字数: ~{args.words}")
    print(f"   后端: {args.backend or '配置默认'}")
    print("   团队: 设计团队 → 写作团队 → 审计团队（含回滚派发）")
    print("-" * 50)

    orchestrator = TeamOrchestrator(
        config_path=args.config,
        default_backend=args.backend,
        api_model=args.api_model,
    )

    def _user_input_fn(round_no: int):
        msg = input(f"\n[第 {round_no} 轮讨论结束] 你想插入什么意见？（直接回车跳过）: ").strip()
        return msg or None

    chapters = orchestrator.write_novel(
        title=args.title,
        genre=args.genre,
        num_chapters=args.chapters,
        words_per_chapter=args.words,
        extra_requirements=args.extra,
        output_dir=args.output,
        user_input_fn=_user_input_fn if args.interactive else None,
    )

    # 最终合并
    merged_path = os.path.join(args.output, "全文合并.md")
    with open(merged_path, "w", encoding="utf-8") as f:
        f.write(f"# 《{args.title}》\n\n")
        f.write(f"> 题材：{args.genre}  \n")
        f.write(f"> 章节数：{args.chapters}  \n")
        f.write(f"> 每章字数：约 {args.words} 字  \n\n")
        f.write("---\n\n")
        for c in chapters:
            f.write(f"## 第{c['chapter']}章\n\n")
            f.write(c["final"])
            f.write("\n\n---\n\n")

    print(f"\n📚 全文已合并至: {merged_path}")
    print("🎉 创作流程结束，感谢使用 Novel-Team！")


if __name__ == "__main__":
    main()
