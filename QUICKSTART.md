# 快速启动指南

## 当前状态
✅ 数据已加载：133,496 条题目
- ck12: 14,210
- studyrate: 652
- 云优学: 91,965
- 华课网校: 25,782
- 圆梦图库: 887

✅ Embedding 索引已构建（model2vec, 256 维）

## 下一步操作

### 1. 安装依赖
```bash
cd D:\Code\Demo
.venv\Scripts\pip install -r requirements.txt
```

### 2. 配置 API Key
创建 `.env` 文件：
```bash
copy .env.example .env
```

编辑 `.env`，填入：
```env
ANTHROPIC_API_KEY=sk-ant-xxx...
HF_ENDPOINT=https://hf-mirror.com
```

### 3. 启动问答系统

**方式一：命令行**
```bash
.venv\Scripts\python.exe src\main.py
```
或双击 `start.bat`

**方式二：Web UI**
```bash
.venv\Scripts\python.exe app.py
```
或双击 `start_web.bat`，然后浏览器打开 http://localhost:7860

### 4. 重建索引（仅在数据变更后需要）
```bash
.venv\Scripts\python.exe src\vector_store.py
```

## 示例对话

```
You: 帮我找 5 道关于生物学的题目
Agent: [使用 search_questions 工具语义检索相关题目...]

You: 有哪些 Biology 的单选题？
Agent: [使用 search_by_subject 和 search_by_section 工具...]

You: stats
Agent: [显示题库统计信息...]
```

## 常见问题

**Q: No module named 'model2vec' / 'gradio'**
A: 使用虚拟环境的 Python 运行，不要用系统 Python：
```bash
.venv\Scripts\python.exe app.py
```

**Q: 模型下载超时？**
A: 在 `.env` 中设置镜像：`HF_ENDPOINT=https://hf-mirror.com`

**Q: 如何只使用部分数据源？**
A: 修改 `config.py` 中的 `DATA_SOURCES` 字典，注释掉不需要的数据源，然后重建索引。
