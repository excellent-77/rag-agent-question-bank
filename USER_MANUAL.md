# 操作手册

RAG + Agent 题库问答系统 — 使用说明

---

## 一、环境要求

| 要求 | 说明 |
|------|------|
| 操作系统 | Windows 10/11 |
| Python | 3.10 或更高版本 |
| 内存 | 至少 2GB 可用 |
| 磁盘 | 约 500MB（含数据和索引） |
| 网络 | 首次运行需要（下载模型），后续仅 API 调用需要 |

---

## 二、安装步骤

### 第 1 步：创建虚拟环境（如果还没有）

```powershell
cd D:\Code\demo
python -m venv .venv
```

### 第 2 步：安装依赖

```powershell
.venv\Scripts\pip install -r requirements.txt
```

### 第 3 步：配置环境变量

复制示例文件并编辑：

```powershell
copy .env.example .env
```

用文本编辑器打开 `.env`，填入实际的 API Key：

```env
ANTHROPIC_API_KEY=sk-ant-你的API密钥
HF_ENDPOINT=https://hf-mirror.com
```

> **说明**：
> - `ANTHROPIC_API_KEY` 从 [Anthropic Console](https://console.anthropic.com/) 获取
> - `HF_ENDPOINT` 是模型下载镜像，国内网络必须设置

### 第 4 步：加载数据（首次使用）

如果 `data/processed/all_questions.json` 不存在，需要先处理原始数据：

```powershell
.venv\Scripts\python.exe src\data_loader.py
```

### 第 5 步：构建向量索引（首次使用）

```powershell
.venv\Scripts\python.exe src\vector_store.py
```

首次运行会：
1. 自动下载 Embedding 模型（约 30MB）
2. 对 13 万条题目进行向量编码（约 30 秒）
3. 保存索引到 `vector_db/embedding_index.pkl`

后续启动会直接加载已有索引（1-2 秒）。

---

## 三、启动系统

### 方式一：Web UI（推荐）

双击 `start_web.bat`，或运行：

```powershell
.venv\Scripts\python.exe app.py
```

启动后控制台会显示：
```
正在初始化 Agent...
启动 Web UI...
Running on local URL: http://0.0.0.0:7860
```

打开浏览器访问 **http://localhost:7860** 即可使用。

### 方式二：命令行

双击 `start.bat`，或运行：

```powershell
.venv\Scripts\python.exe src\main.py
```

在终端中直接输入问题进行交互。

---

## 四、使用方法

### 4.1 基本对话

直接用自然语言提问，系统会自动判断需要使用哪个工具：

| 输入示例 | 系统行为 |
|---------|---------|
| "帮我找 5 道生物学题目" | 语义检索生物学相关题目 |
| "有哪些 Physics 的单选题？" | 按科目+题型筛选 |
| "什么是光合作用？" | 检索相关题目并生成解答 |
| "显示题库统计信息" | 展示数据概览 |

### 4.2 可用的检索能力

| 能力 | 说明 | 示例 |
|------|------|------|
| 语义检索 | 根据含义匹配，不限于关键词 | "植物如何利用阳光" → 找到光合作用相关题 |
| 科目筛选 | Biology, Physics, Chemistry 等 | "找 Chemistry 的题" |
| 题型筛选 | 单选题、简答题、判断题、多选题 | "有哪些简答题" |
| 统计信息 | 查看题库整体分布 | "stats" 或 "统计" |

### 4.3 命令行特殊命令

| 命令 | 功能 |
|------|------|
| `stats` | 显示题库统计 |
| `quit` / `exit` / `q` | 退出程序 |
| `Ctrl+C` | 强制退出 |

### 4.4 Web UI 功能

- **示例问题**：点击底部预置的示例直接发送
- **多轮对话**：上下文连续，可追问
- **Markdown 渲染**：回复中的格式会自动渲染

---

## 五、数据管理

### 5.1 添加新数据源

1. 将新的 JSON 数据文件放入 `sources/` 目录
2. 在 `config.py` 的 `DATA_SOURCES` 字典中添加映射
3. 重新运行数据加载：
   ```powershell
   .venv\Scripts\python.exe src\data_loader.py
   ```
4. 重建索引：
   ```powershell
   .venv\Scripts\python.exe src\vector_store.py
   ```

### 5.2 数据格式要求

JSON 数组，每条数据包含以下字段：

```json
{
  "input": "题目内容",
  "original_answer": "答案",
  "subject": "科目名称",
  "section": "题型（如 单选题）",
  "md5": "唯一标识"
}
```

### 5.3 重建索引

当数据变更后，需要强制重建索引：

```powershell
.venv\Scripts\python.exe -c "import sys; sys.path.insert(0,'src'); from vector_store import VectorStoreManager; m=VectorStoreManager(); m.build_vector_store(force_rebuild=True)"
```

---

## 六、配置说明

### 6.1 环境变量 (.env)

| 变量 | 必填 | 说明 |
|------|------|------|
| `ANTHROPIC_API_KEY` | ✅ | Claude API 密钥 |
| `ANTHROPIC_BASE_URL` | ❌ | API 代理地址（可选） |
| `HF_ENDPOINT` | ❌ | HuggingFace 镜像（国内建议设置） |

### 6.2 系统配置 (config.py)

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| `CHAT_MODEL` | claude-opus-4-6 | 对话使用的 Claude 模型 |
| `TOP_K` | 5 | 默认检索返回条数 |
| `SIMILARITY_THRESHOLD` | 0.7 | 相似度阈值 |

---

## 七、常见问题

### Q1: No module named 'model2vec' / 'gradio'

**原因**：使用了系统 Python 而非虚拟环境的 Python。

**解决**：
```powershell
.venv\Scripts\python.exe app.py
```
或先激活虚拟环境：
```powershell
.venv\Scripts\Activate.ps1
python app.py
```

### Q2: 模型下载超时 / ConnectTimeout

**原因**：无法连接 Hugging Face（网络限制）。

**解决**：在 `.env` 中添加：
```env
HF_ENDPOINT=https://hf-mirror.com
```

### Q3: API 调用失败

**可能原因**：
- API Key 无效或过期 → 检查 `.env` 中的 `ANTHROPIC_API_KEY`
- 网络问题 → 检查网络连接，或设置 `ANTHROPIC_BASE_URL` 使用代理
- 额度用完 → 登录 Anthropic Console 检查用量

### Q4: 内存不足

**说明**：系统运行约需 300MB 内存（索引 + 数据）。

**解决**：关闭其他占用内存的应用。

### Q5: 检索结果不理想

**建议**：
- 尝试换一种表述方式
- 使用更具体的关键词
- 指定科目或题型缩小范围

### Q6: Web UI 无法访问

**检查**：
- 确认控制台显示 "Running on local URL"
- 浏览器访问 `http://localhost:7860`（不是 0.0.0.0）
- 检查防火墙是否阻拦了 7860 端口

---

## 八、文件说明

| 文件 | 用途 |
|------|------|
| `app.py` | Web UI 入口 |
| `src/main.py` | 命令行入口 |
| `src/agent.py` | Agent 核心逻辑（工具定义、对话循环） |
| `src/vector_store.py` | 向量索引构建和检索 |
| `src/data_loader.py` | 原始数据清洗 |
| `config.py` | 全局配置 |
| `start.bat` | 命令行快捷启动 |
| `start_web.bat` | Web UI 快捷启动 |
| `.env` | 环境变量（不要分享给他人） |
| `vector_db/embedding_index.pkl` | 预构建的向量索引 |

---

## 九、安全注意事项

1. **不要分享 `.env` 文件**：其中包含 API 密钥
2. **不要将 `.env` 提交到 Git**：已在 `.gitignore` 中配置
3. **输入限制**：单次输入最大 1000 字符
4. **API 费用**：每次对话消耗 Claude API 额度，注意用量

---

## 十、停止服务

- **命令行模式**：输入 `quit` 或按 `Ctrl+C`
- **Web UI 模式**：在终端按 `Ctrl+C` 停止服务器

---

*文档版本: 2026-06-08*
