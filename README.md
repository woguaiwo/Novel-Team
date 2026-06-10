# Novel-Team 📝🤖

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **AI 智能体协作小说创作框架** —— 让多个拥有不同角色的本地 AI 智能体共同完成一部长篇小说。

## ✨ 核心理念

Novel-Team 模拟真实的人类创作团队，将小说创作拆解为多个专业环节，每个环节由一个**专门的 AI 智能体**负责：

| 智能体 | 职责 | 创作阶段 |
|--------|------|---------|
| 🏛️ **故事架构师** | 世界观、人物设定、分章大纲 | 前期 |
| 🎭 **情节设计师** | 单章场景分解、冲突设计 | 前期 |
| ✍️ **主笔作者** | 撰写完整章节正文 (~4000字) | 中期 |
| 🖌️ **文风编辑** | 润色语言、提升文学质感 | 后期 |
| 🗣️ **对话专家** | 优化对白个性化与潜台词 | 后期 |
| 🔍 **逻辑审查员** | 检查设定一致性与情节合理性 | 质检 |

通过流水线协作，智能体们不仅能分工产出内容，还能**互相反馈、迭代优化**，最终形成连贯、有深度的小说作品。

## 🚀 快速开始

### 1. 环境准备

本项目使用 [Micromamba](https://mamba.readthedocs.io/en/latest/installation/micromamba-installation.html) 管理环境（也兼容 Conda）：

```bash
# 使用环境文件创建
micromamba create -f environment.yml
micromamba activate novelteam

# 或直接使用 pip
pip install -r requirements.txt
```

### 2. 配置模型路径

编辑 `config/novel_config.yaml`，将 `model.path` 指向你的本地模型目录：

```yaml
model:
  path: "/path/to/your/local/Qwen3.5-9B"
  torch_dtype: "bfloat16"
  device_map: "auto"
```

> 本项目默认使用 **Qwen3.5-9B** 模型进行演示，兼容任何支持 `transformers` 的生成式大模型。

### 3. 生成小说

```bash
# 使用默认参数生成 3 章科幻小说
python scripts/generate_novel.py

# 自定义参数
python scripts/generate_novel.py \
  --title "暗夜行者" \
  --genre "赛博朋克悬疑" \
  --chapters 5 \
  --words 4000 \
  --extra "主角是失去记忆的黑客；包含虚拟与现实双线叙事"
```

创作产物将保存在 `output/` 目录下：

```
output/
├── 00_顶层设计.md
├── 第01章_细纲.md
├── 第01章_正文.md
├── 第01章_审查报告.md
├── 第02章_...
├── 第03章_...
└── 全文合并.md
```

### 4. 快速测试

若只想测试单章生成效果（验证环境与提示词）：

```bash
python scripts/test_chapter.py
```

## 🏗️ 项目架构

```
Novel-Team/
├── config/
│   └── novel_config.yaml          # 全局配置（模型、生成参数、智能体参数）
├── novel_team/
│   ├── agents/                    # 智能体角色定义
│   │   ├── base_agent.py          # 抽象基类
│   │   ├── architect.py           # 故事架构师
│   │   ├── plot_designer.py       # 情节设计师
│   │   ├── writer.py              # 主笔作者
│   │   ├── editor.py              # 文风编辑
│   │   ├── continuity_checker.py  # 逻辑审查员
│   │   └── dialogue_specialist.py # 对话专家
│   ├── engine/
│   │   ├── llm_engine.py          # LLM 加载与推理封装
│   │   └── team_orchestrator.py   # 团队协作流水线
│   ├── prompts/
│   │   └── templates.py           # 系统提示词模板
│   └── utils/
│       └── text_utils.py          # 文本处理工具
├── scripts/
│   ├── generate_novel.py          # 小说生成主脚本
│   └── test_chapter.py            # 单章快速测试脚本
├── output/                        # 创作产物输出目录
├── requirements.txt
├── environment.yml
└── README.md
```

## 🎛️ 配置说明

`config/novel_config.yaml` 中的关键参数：

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `model.path` | 本地模型路径 | `"/ssddata2/.../Qwen3.5-9B"` |
| `model.torch_dtype` | 推理精度 | `bfloat16` |
| `model.device_map` | 设备分配 | `auto` (多卡自动分配) |
| `generation.default_temperature` | 默认采样温度 | `0.75` |
| `agents.writer.max_tokens` | 主笔作者最大生成长度 | `7000` |
| `agents.writer.temperature` | 主笔作者创意度 | `0.85` |

## 🧠 扩展与定制

### 添加新角色

1. 在 `novel_team/prompts/templates.py` 中定义系统提示词。
2. 在 `novel_team/agents/` 中继承 `BaseAgent` 实现新角色。
3. 在 `novel_team/engine/team_orchestrator.py` 中注册并编排进流水线。

### 更换模型

只要模型支持 `transformers` 的 `AutoModelForCausalLM` 与 `apply_chat_template`，
直接修改 `config/novel_config.yaml` 中的 `model.path` 即可无缝切换。

## 📜 开源协议

本项目采用 [MIT License](LICENSE) 开源，欢迎自由使用、修改与分发。

## 🤝 贡献指南

欢迎提交 Issue 与 PR！无论是：

- 优化提示词以提升生成质量
- 添加新的智能体角色
- 支持更多模型后端（如 vLLM、llama.cpp）
- 改进协作逻辑与反馈机制

我们都非常期待你的贡献。

## 🙏 致谢

- [Hugging Face Transformers](https://github.com/huggingface/transformers)
- [Qwen](https://github.com/QwenLM/Qwen) 系列大语言模型

---

> *"一个人写小说是孤独的，但一个团队写小说——即使全是 AI——也能碰撞出意想不到的火花。"*
