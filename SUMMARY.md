# 项目总结

## RAG + Agent 题库问答系统

一个基于语义检索 + Claude Agent 的智能题库问答系统。

---

## 核心架构

```
用户输入 → 界面层(CLI/Web) → Agent → Claude API + 向量检索 → 回答
```

## 关键数据

- **题目数量**: 133,496 条
- **数据源**: 5 个（ck12, studyrate, 云优学, 华课网校, 圆梦图库）
- **向量维度**: 256（model2vec）
- **可用工具**: 4 个（语义检索、科目筛选、题型筛选、统计）

## 技术选型

| 组件 | 技术 | 理由 |
|------|------|------|
| 大模型 | Claude Opus (Anthropic SDK) | 直接使用 Tool Use，不依赖框架 |
| 向量化 | model2vec | 纯 numpy，无 GPU 需求，30 秒构建索引 |
| Web UI | Gradio | 最少代码实现聊天界面 |
| 存储 | pickle + numpy | 简单直接，适合当前数据规模 |

## 使用方式

| 方式 | 命令 | 说明 |
|------|------|------|
| 命令行 | `start.bat` 或 `.venv\Scripts\python.exe src\main.py` | 终端交互 |
| Web UI | `start_web.bat` 或 `.venv\Scripts\python.exe app.py` | 浏览器 localhost:7860 |

## 相关文档

- [README.md](README.md) — 项目介绍
- [QUICKSTART.md](QUICKSTART.md) — 快速启动
- [LEARNING_REPORT.md](LEARNING_REPORT.md) — 详细学习报告
- [USER_MANUAL.md](USER_MANUAL.md) — 操作手册
- [PROJECT_REVIEW.md](PROJECT_REVIEW.md) — 项目检查报告
- [FIXES.md](FIXES.md) — 修复和改进记录

---

*更新时间: 2026-06-08*
