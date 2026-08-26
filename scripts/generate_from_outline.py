#!/usr/bin/env python3
"""
根据已有故事大纲，跳过设计阶段，直接产出整本小说（写作团队 → 审计团队 → 回滚）。

用法:
    python scripts/generate_from_outline.py \
        --outline output/sample/00_故事大纲.md \
        --title "雾港来客" --genre "蒸汽朋克悬疑" --chapters 5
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
    parser = argparse.ArgumentParser(description="根据大纲产出整本小说（写作+审计+回滚）")
    parser.add_argument("--outline", type=str, required=True, help="故事大纲文件路径")
    parser.add_argument("--title", type=str, default="雾港来客", help="小说标题")
    parser.add_argument("--genre", type=str, default="蒸汽朋克悬疑", help="题材类型")
    parser.add_argument("--chapters", type=int, default=5, help="章节数")
    parser.add_argument("--words", type=int, default=4000, help="每章目标字数")
    parser.add_argument("--output", type=str, default="output/novel", help="输出目录")
    parser.add_argument("--config", type=str, default=None, help="配置文件路径")
    parser.add_argument("--backend", type=str, default=None, choices=["local", "api"], help="覆盖默认后端")
    parser.add_argument("--api-model", type=str, default=None, help="覆盖 API 模型 ID")
    args = parser.parse_args()

    with open(args.outline, "r", encoding="utf-8") as f:
        blueprint = f.read().strip()
    if not blueprint:
        raise SystemExit(f"大纲文件为空: {args.outline}")

    print(f"📄 已读取大纲: {args.outline}（{len(blueprint)} 字符）")

    orchestrator = TeamOrchestrator(
        config_path=args.config,
        default_backend=args.backend,
        api_model=args.api_model,
    )
    # 跳过设计阶段，直接复用已有大纲
    orchestrator.blueprint = blueprint

    chapters = orchestrator.write_novel(
        title=args.title,
        genre=args.genre,
        num_chapters=args.chapters,
        words_per_chapter=args.words,
        output_dir=args.output,
    )

    # 合并全文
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
    print("🎉 创作流程结束！")


if __name__ == "__main__":
    main()
