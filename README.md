# RAG + Agent 题库问答系统

一个基于 **RAG（检索增强生成）+ Agent** 架构的题库问答系统，支持多数据源题库的智能语义检索和问答。

## 功能特点

- **语义检索**: 基于 Embedding 向量相似度检索相关题目（理解语义，不只是关键词匹配）
- **Agent 工具调用**: 支持按科目、题型筛选题目
- **多数据源支持**: 整合多个题库数据源（ck12, studyrate, 云优学等），共 133,496 条题目
- **智能问答**: 结合检索结果，由 Claude 生成详细解答
- **双端界面**: 命令行（CLI）和 Web UI（Gradio）两种使用方式

## 项目结构

```
Demo/
├── sources/              # 原始数据文件
├── data/processed/       # 清洗后的题库数据
├── vector_db/            # 向量索引存储
├── src/
│   ├── data_loader.py    # 数据加载和预处理
│   ├── vector_store.py   # Embedding 向量存储和检索
│   ├── agent.py          # Agent 逻辑和工具定义
│   └── main.py           # 命令行入口
├── app.py                # Web UI 入口（Gradio）
├── config.py             # 配置文件
├── requirements.txt      # 依赖包
├── start.bat             # 命令行启动脚本
├── start_web.bat         # Web UI 启动脚本
└── README.md
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件（参考 `.env.example`）并配置：
- `ANTHROPIC_API_KEY`: Claude API Key（用于对话）
- `HF_ENDPOINT`: Hugging Face 镜像地址（国内网络需要，如 `https://hf-mirror.com`）

### 3. 加载数据

```bash
python src/data_loader.py
```

### 4. 运行系统

```bash
# 命令行模式
python src/main.py

# Web UI 模式（浏览器打开 http://localhost:7860）
python app.py
```

或使用快捷脚本：双击 `start.bat`（命令行）或 `start_web.bat`（Web UI）

## 使用示例

```
"帮我找 5 道关于生物学的选择题"
"有哪些 Biology 相关的题目？"
"什么是裸子植物？它们有什么特点？"
"显示题库统计信息"
```

## 技术栈

- **Anthropic SDK**: Claude API 调用与 Tool Use
- **model2vec**: 文本语义向量化（纯 numpy，无需 GPU）
- **Gradio**: Web UI 界面
- **Python 3.10+**: 运行环境

## 学习要点

1. **数据处理**: 如何清洗和标准化题库数据
2. **语义检索**: 如何用 Embedding 构建和查询向量索引
3. **Agent 设计**: 如何定义工具和实现工具调用循环
4. **Prompt 工程**: 如何设计有效的提示词
