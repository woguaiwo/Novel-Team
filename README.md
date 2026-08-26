# Novel-Team 📝🤖

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **AI 智能体协作小说创作框架** —— 让多个拥有不同角色的本地 AI 智能体共同完成一部长篇小说。

## ✨ 核心理念

Novel-Team 模拟真实的人类创作团队，将小说创作拆分为 **设计 / 写作 / 审计** 三支专业团队，
每支团队由多个**智能体职工角色**组成：

| 团队 | 职责 | 成员（示例，可扩展） |
|------|------|---------------------|
| 🏛️ **设计团队** | 群聊讨论 + 角色/世界/故事/大纲设计 | 角色设计师、世界设计师、故事设计师、大纲编排师×2、情节设计师 |
| ✍️ **写作团队** | 写作、语言润色、篇幅控制、语气、描述方式 | 主笔作者、文风编辑、对话专家 |
| 🔍 **审计团队** | 审查产品、审查构思、审查语言、篇幅 | 逻辑审查员 |

三团队按「设计 → 写作 → 审计」流水线协作，审计团队可把作品**回滚**：
- 回滚到**写作团队** → 修改后重新交给审计团队；
- 回滚到**设计团队** → 重新走一遍 设计 → 写作 → 审计。

> **设计团队内部流程**：用户需求 → **群聊讨论**（各角色按人设提问/答疑/记录注意事项，
> 大纲编排师判定收敛，用户可插入发言）→ 流水线（角色设计师+世界设计师 → 故事设计师 →
> 大纲编排师×2 独立编排 → 合并）→ 完整故事大纲。

通过相互反馈、迭代优化，最终形成连贯、有深度的小说作品。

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

### 2. 配置后端（本地模型 / OpenAI 兼容 API）

Novel-Team 同时支持两类后端，并可在**细粒度**上随意切换：

| 后端 | 说明 | 依赖 |
|------|------|------|
| `local` | 本地 transformers 模型 | 需安装 torch / transformers |
| `api` | OpenAI 兼容接口（如 tokenriver 等中转服务） | 仅需 requests |

敏感信息（`api_key` 等）单独放在 `config/secrets.yaml`（已被 `.gitignore` 忽略，不会提交到版本库）。
先复制模板并填入真实值：

```bash
cp config/secrets.example.yaml config/secrets.yaml
# 然后编辑 config/secrets.yaml 填入你的 API Key
```

`config/secrets.yaml` 结构：

```yaml
backend:
  api:
    api_key: "tr_YOUR_API_KEY_HERE"
```

编辑 `config/novel_config.yaml`（不含任何密钥）：

```yaml
backend:
  default: "api"                            # 全局默认后端：local / api
  api:
    base_url: "https://api.tokenriver.cn"   # API 域名（不含 /v1/chat/completions）
    model: "qwen3.7-flash"                  # 模型 ID
    enable_thinking: true                   # 思考模式（CoT）默认开启，思考内容不会写入正文

model:                                      # 仅 backend=local 时生效
  path: "/path/to/your/local/Qwen3.5-9B"
  torch_dtype: "bfloat16"
  device_map: "auto"
```

**细粒度切换**：每个智能体都可以单独指定后端与模型（不填则继承 `backend.default`）：

```yaml
agents:
  architect:
    backend: "local"          # 架构师用本地模型
  writer:
    backend: "api"            # 主笔作者用云端 API
    model: "qwen3.7-flash"    # 覆盖模型 ID
```

> 也可通过命令行临时覆盖：`--backend local|api`、`--api-model <模型ID>`。
> 纯 API 模式下无需安装 torch / transformers（本地依赖已延迟导入）。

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
├── 00_顶层设计.md          # 设计团队
├── 第01章_细纲.md          # 设计团队
├── 第01章_正文.md          # 写作团队
├── 第01章_审计报告.md      # 审计团队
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
│   │   ├── llm_engine.py          # 本地后端（transformers）
│   │   ├── api_llm.py             # OpenAI 兼容 API 后端
│   │   ├── llm_factory.py         # 后端工厂（细粒度切换）
│   │   ├── cycle.py               # 三团队协作循环（含回滚派发）
│   │   └── team_orchestrator.py   # 团队编排
│   ├── teams/
│   │   ├── base_team.py           # 团队基类（职工角色容器）
│   │   ├── group_chat.py          # 设计团队群聊讨论引擎
│   │   ├── design_team.py         # 设计团队（群聊 + 流水线）
│   │   ├── writing_team.py        # 写作团队
│   │   ├── audit_team.py          # 审计团队
│   │   └── verdicts.py            # 审计判定与回滚决策
│   ├── prompts/
│   │   └── templates.py           # 系统提示词模板
│   └── utils/
│       ├── config.py              # 集中式配置加载（合并 secrets）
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
| `backend.default` | 默认后端 | `"api"`（可选 `local`） |
| `backend.api.base_url` | API 域名 | `"https://api.tokenriver.cn"` |
| `backend.api.model` | API 模型 ID | `"qwen3.7-flash"` |
| `backend.api.enable_thinking` | 是否开启思考模式（CoT） | `true` |
| `teams.design.members` | 设计团队成员 | `[character_designer, world_designer, story_designer, outline_orchestrator, plot_designer]` |
| `teams.writing.members` | 写作团队成员 | `[writer, atmosphere_polisher, character_polisher, plot_polisher]` |
| `teams.audit.members` | 审计团队成员 | `[continuity_checker]` |
| `teams.max_design_iterations` | 回滚到设计团队的最大次数 | `3` |
| `teams.max_writing_iterations` | 回滚到写作团队的最大次数 | `3` |
| `model.path` | 本地模型路径 | `"/ssddata2/.../Qwen3.5-9B"` |
| `model.torch_dtype` | 推理精度 | `bfloat16` |
| `model.device_map` | 设备分配 | `auto` (多卡自动分配) |
| `generation.default_temperature` | 默认采样温度 | `0.75` |
| `agents.writer.max_tokens` | 主笔作者最大生成长度（含 CoT 思考预算） | `16000` |
| `agents.writer.temperature` | 主笔作者创意度 | `0.85` |

## 🧠 扩展与定制

### 添加新角色（加入某支团队）

1. 在 `novel_team/prompts/templates.py` 中定义系统提示词。
2. 在 `novel_team/agents/` 中继承 `BaseAgent` 实现新角色。
3. 在 `novel_team/engine/team_orchestrator.py` 的 `AGENT_REGISTRY` 中注册角色名。
4. 在 `config/novel_config.yaml` 的 `teams.<团队>.members` 中加入该角色名；
   并按需在对应团队（`design_team.py` / `writing_team.py` / `audit_team.py`）的编排方法中接入其 `run()`。

### 经验库（沉淀用户反馈）

用户反馈与写作教训沉淀在 `config/experience_base.yaml`，各智能体在运行时**自动**把
相关经验注入系统提示词（键 = 智能体名称，`_global` = 通用）。只需编辑该文件即可让
对应智能体下次运行时遵守新的经验，无需改代码。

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
