# 贡献指南

感谢你对 Novel-Team 的兴趣！以下是参与项目的方式。

## 如何贡献

### 报告问题

如果你发现了 bug 或有功能建议，请通过 GitHub Issue 提交，并尽量包含：

- 问题描述与复现步骤
- 运行环境（Python版本、GPU型号、模型名称）
- 相关日志或错误信息

### 提交代码

1. Fork 本仓库
2. 创建你的特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add some amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 打开 Pull Request

### 代码规范

- 遵循 PEP 8 编码规范
- 新增功能需附带简要测试
- 修改提示词时请在 PR 中说明预期效果

## 开发设置

```bash
micromamba create -f environment.yml
micromamba activate novelteam
pip install -e ".[dev]"
pytest tests/
```

## 讨论

欢迎通过 GitHub Discussions 交流创意，比如：

- 新的智能体角色设计
- 提示词调优经验
- 不同模型的兼容性测试
