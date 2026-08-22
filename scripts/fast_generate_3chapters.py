#!/usr/bin/env python3
"""
快速生成 3 章小说（15 分钟极速版）
流程精简：故事架构师 -> 主笔作者 × 3，跳过其他所有中间环节
"""

import argparse
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from novel_team.engine.llm_factory import build_llm


def main():
    parser = argparse.ArgumentParser(description="快速生成 3 章小说（极速版）")
    parser.add_argument(
        "--backend",
        type=str,
        default=None,
        choices=["local", "api"],
        help="覆盖默认后端（local=本地模型，api=OpenAI兼容接口）",
    )
    parser.add_argument("--api-model", type=str, default=None, help="覆盖 API 模型 ID")
    args = parser.parse_args()

    print("🚀 快速模式启动：故事架构师 + 主笔作者直接出稿")
    print(f"   后端: {args.backend or '配置默认'}")
    print("-" * 50)

    llm = build_llm(backend=args.backend, model=args.api_model)

    title = "星辰归途"
    genre = "科幻冒险"
    chapters = 3
    words = 4000

    # 1. 架构师：一次性生成精简大纲
    print("\n[故事架构师] 正在构思大纲...")
    architect_prompt = f"""
请为小说《{title}》（{genre}）撰写极简顶层设计，控制在1500字以内：

1. 世界观：时间、空间、核心规则（300字）
2. 人物：3-5位核心角色的姓名、身份、性格、关系（400字）
3. 3章大纲：每章用一段话概括核心冲突与转折点（每段200字）

要求：中文，信息密度高，不要废话。
"""
    blueprint = llm.chat(
        system_prompt="你是一位高效的故事架构师，擅长用极简语言构建小说骨架。",
        user_prompt=architect_prompt,
        max_new_tokens=8000,
        temperature=0.8,
    )
    print("[故事架构师] 大纲完成。\n")

    os.makedirs("output/fast_novel", exist_ok=True)
    with open("output/fast_novel/00_大纲.md", "w", encoding="utf-8") as f:
        f.write(f"# 《{title}》大纲\n\n{blueprint}\n")

    # 2. 主笔作者：逐章撰写
    chapter_texts = []
    for i in range(1, chapters + 1):
        print(f"\n[主笔作者] 正在撰写第 {i} 章...")
        prev_snippet = chapter_texts[-1][-200:] if chapter_texts else ""

        writer_prompt = f"""
【故事顶层设计】
{blueprint}

【前章结尾衔接】
{prev_snippet if prev_snippet else "（本章为第一章）"}

请撰写第 {i} 章完整正文。
要求：
- 纯叙事文本，不要使用 Markdown 标题、列表。
- 字数约 {words} 汉字（允许 ±300 字浮动）。
- 第三人称有限视角，深入主角内心。
- 环境、动作、心理描写丰富，对白自然。
- 开头有吸引力，结尾留有余韵。
- 中文双引号 "" 表示对话。
"""
        chapter = llm.chat(
            system_prompt="你是一位才华横溢的主笔小说家，擅长将情节转化为沉浸式叙事长文。直接输出正文，不要分析。",
            user_prompt=writer_prompt,
            max_new_tokens=16000,
            temperature=0.85,
        )
        chapter_texts.append(chapter)

        with open(f"output/fast_novel/第{i:02d}章.md", "w", encoding="utf-8") as f:
            f.write(f"# 第{i}章\n\n{chapter}\n")

        import re
        cn_chars = len(re.findall(r'[\u4e00-\u9fff]', chapter))
        print(f"[主笔作者] 第 {i} 章完成，中文字数：{cn_chars}")

    # 3. 合并全文
    merged = f"# 《{title}》\n\n> 题材：{genre}  \n> 章节数：{chapters}  \n\n---\n\n"
    for idx, text in enumerate(chapter_texts, 1):
        merged += f"## 第{idx}章\n\n{text}\n\n---\n\n"

    with open("output/fast_novel/全文合并.md", "w", encoding="utf-8") as f:
        f.write(merged)

    print("\n✅ 快速生成完成！输出目录: output/fast_novel/")
    print("📚 全文合并: output/fast_novel/全文合并.md")


if __name__ == "__main__":
    main()
