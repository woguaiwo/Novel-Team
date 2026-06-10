# Novel-Team Agent 开发指南

## 项目结构约定

- Python 代码遵循 PEP 8 规范。
- 所有提示词模板集中放在 `novel_team/prompts/templates.py`，便于统一调优。
- 智能体业务逻辑放在 `novel_team/agents/`，每个角色一个文件。
- 脚本入口放在 `scripts/`，避免与包内模块耦合。

## 添加新智能体的标准流程

1. **编写系统提示词** → `novel_team/prompts/templates.py`
2. **实现 Agent 类** → `novel_team/agents/your_agent.py`
   - 继承 `BaseAgent`
   - 实现 `run(self, **kwargs) -> str`
   - 通过 `self.ask(user_prompt)` 调用 LLM
3. **导出类** → `novel_team/agents/__init__.py`
4. **编排进流水线** → `novel_team/engine/team_orchestrator.py`
5. **更新 README** 说明新角色职责

## LLM 调用规范

- 禁止在 `BaseAgent` 之外直接调用 `LLMEngine.generate`。
- 所有 temperature / max_tokens 应通过配置文件读取，允许按角色差异化。
- 生成结果需做 `.strip()` 处理，去除首尾空白。

## 调试技巧

- 使用 `scripts/test_chapter.py` 快速验证新角色的提示词效果。
- 若显存不足，可在 `config/novel_config.yaml` 中将 `model.torch_dtype` 改为 `float16` 或尝试 `load_in_8bit`。
- 审查报告中的 `【需修改】` 关键字会触发自动重写逻辑，可在 `TeamOrchestrator.write_chapter` 中调整判定规则。
