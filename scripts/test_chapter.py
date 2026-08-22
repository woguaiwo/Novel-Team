#!/usr/bin/env python3
"""
快速测试脚本: 仅生成单章，用于验证环境与提示词效果
====================================================
用法:
    python scripts/test_chapter.py
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from novel_team.engine.llm_factory import build_llm
from novel_team.agents import LeadWriter, PlotDesigner


def main():
    print("🧪 Novel-Team 单章快速测试")
    print("-" * 50)

    llm = build_llm()

    # 快速设定
    story_blueprint = """
【世界观】
近未来，人类已建立火星殖民地。主角林深是一名星际考古学家，专门调查古代文明遗迹。

【人物】
- 林深：32岁，考古学家，冷静、好奇心强，左臂是机械义肢。
- 苏晴：29岁，火星殖民地工程师，林深的前同事，性格直率。

【大纲】
第一章：林深在火星荒漠中发现一处异常信号，深入地下遗迹，遭遇未知防御机制。
""".strip()

    chapter_outline = """
【本章目标】
建立火星世界的荒凉感，引入主角林深，发现他追踪的信号源，并进入遗迹。

【场景分解】
1. 火星地表：林深独自驾车穿越沙尘暴，抵达坐标点。
2. 地下入口：发现伪装成岩石的金属门，破解 ancient locking mechanism。
3. 遗迹大厅：宏伟的地下空间，中央悬浮着发光核心。
4. 冲突：防御机制启动，林深的机械臂受损，悬念收尾。
""".strip()

    print("\n[1/2] 正在测试情节设计师...")
    designer = PlotDesigner(llm)
    outline = designer.run(
        chapter_number=1,
        story_blueprint=story_blueprint,
        previous_summary="",
    )
    print("\n--- 生成的细纲 ---\n")
    print(outline[:1000] + "...\n")

    print("\n[2/2] 正在测试主笔作者...")
    writer = LeadWriter(llm)
    chapter_text = writer.run(
        chapter_number=1,
        story_blueprint=story_blueprint,
        chapter_outline=outline,
        previous_text="",
    )
    print("\n--- 生成的章节正文（前1500字） ---\n")
    print(chapter_text[:1500] + "...\n")

    # 统计字数
    import re
    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', chapter_text))
    print(f"📊 本章节中文字符数: {chinese_chars}")

    # 保存
    os.makedirs("output", exist_ok=True)
    with open("output/test_chapter_01.md", "w", encoding="utf-8") as f:
        f.write("# 测试章节\n\n")
        f.write(chapter_text)
    print("\n✅ 测试章节已保存至 output/test_chapter_01.md")


if __name__ == "__main__":
    main()
