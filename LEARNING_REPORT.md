# RAG + Agent 题库问答系统 — 学习报告

## 一、项目简介

本项目是一个基于 **RAG（检索增强生成）+ Agent（智能代理）** 架构的题库问答系统。它将 13 万余条题目数据通过 Embedding 模型转换为语义向量并建立索引，通过自然语言对话实现智能检索和问答。

**一句话概括**：用户用自然语言提问，AI 自动调用工具从题库中检索相关题目，再组织语言回答用户。

---

## 二、核心概念解释

### 2.1 什么是 RAG？

**RAG = Retrieval-Augmented Generation（检索增强生成）**

传统大模型（如 ChatGPT、Claude）只能依赖训练时学到的知识回答问题。RAG 的思路是：

```
用户提问 → 先从知识库中检索相关内容 → 把检索结果和问题一起交给大模型 → 生成更准确的回答
```

**类比**：考试时允许翻书。大模型是学生，知识库是课本，RAG 就是让学生带着课本答题。

**本项目中的体现**：
- 知识库 = 13 万条题目数据
- 检索方式 = model2vec 语义向量 + 余弦相似度
- 生成 = Claude 大模型基于检索结果回答

### 2.2 什么是 Agent？

**Agent = 能自主决策并使用工具的 AI 代理**

普通聊天机器人只能生成文本。Agent 可以：
1. 理解用户意图
2. **自己决定**调用哪个工具
3. 获取工具返回的结果
4. 基于结果生成最终回答

**类比**：普通 AI 是一个只会说话的人，Agent 是一个能打电话、查资料、发邮件的助理。

**本项目中的体现**：
- Agent 有 4 个工具可用（检索题目、按科目筛选、按题型筛选、查看统计）
- Claude 根据用户问题自动选择合适的工具
- 工具执行后，Agent 整理结果回复用户

### 2.3 什么是 Tool Use（工具调用）？

Claude 的 Tool Use 机制允许模型在对话中"调用函数"：

```
用户: "帮我找 5 道生物学题目"
     ↓
Claude 分析意图，决定调用 search_questions 工具
     ↓
系统执行 search_questions(query="生物学", k=5)
     ↓
将检索结果返回给 Claude
     ↓
Claude 整理结果，用自然语言回复用户
```

### 2.4 什么是 Embedding（文本嵌入）？

**Embedding = 将文本映射到高维向量空间的技术**

Embedding 模型能把一段文本转化为一个固定长度的数字向量（如 256 维），使得语义相似的文本在向量空间中距离更近。

**与 TF-IDF 的区别**：
- TF-IDF 只看词汇是否重叠（关键词匹配）
- Embedding 理解语义（"光合作用" 和 "植物利用阳光制造养分" 在向量空间中距离很近）

**本项目用法**：
- 使用 `model2vec`（potion-base-8M 模型），纯 numpy 实现，无需 GPU
- 每道题目被编码为 256 维向量
- 用户查询也被编码为向量，通过余弦相似度找到最相关的题目

**余弦相似度**：
```
                A · B
cos(θ) = ─────────────────
           ||A|| × ||B||

值域: [-1, 1]（归一化后通常为 [0, 1]）
1 = 语义完全相同
0 = 完全不相关
```

---

## 三、系统架构

### 3.1 整体流程图

```
┌─────────────────────────────────────────────────────────────────┐
│                        系统架构全景图                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────┐    ┌──────────────┐    ┌─────────────────┐        │
│  │  用户输入  │───→│  界面层       │───→│  agent.py       │        │
│  │  (自然语言) │    │  main.py(CLI) │    │  (Agent 核心)   │        │
│  └──────────┘    │  app.py (Web) │    └────────┬────────┘        │
│                   └──────────────┘             │                  │
│                                  ┌─────────────┼────────────┐    │
│                                  │             │            │    │
│                                  ▼             ▼            ▼    │
│                       ┌──────────────┐  ┌──────────────┐  ┌─────┐│
│                       │ Claude API   │  │ vector_store │  │stats││
│                       │ (大模型推理)  │  │ (向量检索)   │  │(统计)││
│                       └──────────────┘  └──────┬───────┘  └─────┘│
│                                                │                  │
│                                                ▼                  │
│                                       ┌─────────────────┐        │
│                                       │ Embedding 索引   │        │
│                                       │ (133,496 条题目) │        │
│                                       └─────────────────┘        │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

### 3.2 数据流向

```
原始数据 (sources/)
    │
    ▼  [data_loader.py 清洗和标准化]
处理后数据 (data/processed/all_questions.json)
    │
    ▼  [vector_store.py 使用 sentence-transformers 编码为向量]
向量索引 (vector_db/embedding_index.pkl)
    │
    ▼  [agent.py 语义检索和问答]
用户交互 (main.py / app.py)
```

---

## 四、项目文件结构详解

```
demo/
├── config.py                # 全局配置（路径、API Key、模型名称）
├── requirements.txt         # Python 依赖包清单
├── .env                     # 环境变量（API Key，不提交到 Git）
├── .env.example             # 环境变量模板
├── app.py                   # Gradio Web UI 入口
├── start.bat                # Windows 快捷启动脚本
│
├── sources/                 # 原始数据（5 个数据源的 JSON 文件）
│   ├── ck12.json            # CK-12 教育平台数据（英文）
│   ├── studyrate.json       # StudyRate 数据
│   ├── 云优学.json          # 云优学平台数据（中文）
│   ├── 华课网校.json         # 华课网校数据
│   └── 圆梦图库.json         # 圆梦图库数据
│
├── data/processed/          # 清洗后的结构化数据
│   ├── all_questions.json   # 合并后的全部题目（133,496 条）
│   ├── statistics.json      # 数据统计信息
│   └── xxx_cleaned.json     # 各数据源的清洗结果
│
├── vector_db/               # 向量数据库存储目录
│   └── embedding_index.pkl  # Embedding 索引文件（pickle 序列化）
│
└── src/                     # 源代码目录
    ├── __init__.py           # Python 包标识文件
    ├── data_loader.py        # 数据加载和清洗模块
    ├── vector_store.py       # 向量存储和检索模块
    ├── agent.py              # Agent 核心逻辑模块
    ├── main.py               # 命令行交互入口
    └── test_config.py        # 配置测试脚本
```

---

## 五、各模块源码解读

### 5.1 config.py — 全局配置

**作用**：集中管理项目所有配置项，避免硬编码。

```python
# 项目路径配置
BASE_DIR = Path(__file__).parent          # 项目根目录
SOURCES_DIR = BASE_DIR / "sources"        # 原始数据目录
PROCESSED_DIR = DATA_DIR / "processed"    # 处理后数据目录
VECTOR_DB_DIR = BASE_DIR / "vector_db"    # 向量索引目录

# API 配置（从环境变量读取，保护密钥安全）
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
ANTHROPIC_BASE_URL = os.getenv("ANTHROPIC_BASE_URL", None)

# 模型配置
CHAT_MODEL = "claude-opus-4-6"

# 检索配置
TOP_K = 5                    # 默认返回前 5 条结果
SIMILARITY_THRESHOLD = 0.7   # 相似度阈值
```

**知识点**：
- `os.getenv()` 从环境变量读取敏感信息，不在代码中暴露密钥
- `Path` 对象处理路径，跨平台兼容

---

### 5.2 data_loader.py — 数据加载和清洗

**作用**：将 5 个不同格式的原始数据源统一清洗为标准格式。

**核心逻辑**：

```python
def clean_question(self, question: Dict) -> Dict:
    """将原始数据标准化为统一格式"""
    cleaned = {
        'id': question.get('md5', ''),
        'question': question.get('input', '').strip(),    # 题目内容
        'answer': question.get('original_answer', ''),    # 答案
        'subject': question.get('subject', ''),           # 科目
        'section': question.get('section', ''),           # 题型
        'data_source': question.get('data_source', ''),   # 来源
    }
    # 过滤掉问题为空的数据
    if not cleaned['question']:
        return None
    return cleaned
```

**数据清洗流程**：
1. 逐一加载 5 个 JSON 数据源文件
2. 每条数据提取关键字段，去除空白字符
3. 过滤掉无效数据（如问题为空）
4. 保存清洗结果和统计信息

**学习要点**：
- 数据清洗是所有 AI 项目的第一步
- 不同数据源字段名可能不同，需要映射和标准化
- 使用 `tqdm` 显示进度条，提升用户体验

---

### 5.3 vector_store.py — 向量存储和检索

**作用**：将文本数据通过 Embedding 模型转换为语义向量，实现基于语义相似度的检索。

**核心逻辑**：

```python
from model2vec import StaticModel

EMBEDDING_MODEL = "minishlab/potion-base-8M"

class VectorStoreManager:
    def build_vector_store(self):
        """构建 Embedding 索引"""
        # 1. 为每道题目构建文档内容
        documents = []
        for q in self.questions:
            content = q['question']
            if q.get('answer'):
                content += " " + q['answer']
            if q.get('subject'):
                content += " " + q['subject']
            documents.append(content)

        # 2. 使用 model2vec 编码为向量
        model = StaticModel.from_pretrained(EMBEDDING_MODEL)
        self.embeddings = model.encode(documents, show_progress_bar=True)

        # 3. 归一化（方便后续用点积代替余弦相似度）
        norms = np.linalg.norm(self.embeddings, axis=1, keepdims=True)
        self.embeddings = self.embeddings / norms

    def search(self, query: str, k: int = 5):
        """检索相关题目"""
        # 1. 将查询编码为向量并归一化
        query_vec = model.encode([query])
        query_vec = query_vec / np.linalg.norm(query_vec)
        # 2. 计算与所有题目的相似度（归一化后点积 = 余弦相似度）
        similarities = (query_vec @ self.embeddings.T).flatten()
        # 3. 取相似度最高的 k 条
        top_indices = similarities.argsort()[-k:][::-1]
        return [self.questions[i] for i in top_indices]
```

**关键设计决策**：
| 决策 | 选择 | 原因 |
|------|------|------|
| 模型 | model2vec (potion-base-8M) | 纯 numpy 实现，无需 PyTorch/GPU，兼容 Python 3.14 |
| 维度 | 256 维 | 体积小、速度快，13万条索引文件仅约 130MB |
| 归一化 | 手动 L2 normalize | 归一化后点积等价于余弦相似度，计算更快 |
| pickle 存储 | 保存 embeddings + questions | 避免每次启动重新编码 13 万条数据 |

**语义检索 vs 关键词检索**：
```
查询: "植物如何利用阳光制造能量"

关键词检索 (TF-IDF):
  ✗ 找不到结果（题目中没有完全匹配的词）

语义检索 (Embedding):
  ✓ 找到 "光合作用是绿色植物利用光能..." 的相关题目
  （因为语义相近，向量距离很小）
```

---

### 5.4 agent.py — Agent 核心逻辑

**作用**：实现 AI Agent，协调大模型和工具完成用户任务。

**Tool Use 工作流程**：

```
┌──────────┐     ┌───────────────┐     ┌──────────────┐
│ 用户消息  │────→│  Claude API   │────→│ stop_reason? │
└──────────┘     └───────────────┘     └──────┬───────┘
                                               │
                              ┌────────────────┼────────────┐
                              │                             │
                         "tool_use"                    "end_turn"
                              │                             │
                              ▼                             ▼
                    ┌──────────────────┐         ┌──────────────┐
                    │ 执行对应工具      │         │ 提取文本回复  │
                    │ 返回结果给 Claude  │         │ 返回给用户    │
                    └────────┬─────────┘         └──────────────┘
                             │
                             └──→ 再次调用 Claude API（带上工具结果）
                                  → 回到 "stop_reason?" 判断
```

**工具定义格式**（Claude Tool Use 标准）：

```python
{
    "name": "search_questions",             # 工具名称
    "description": "根据关键词检索题目",      # 告诉 AI 这个工具做什么
    "input_schema": {                        # JSON Schema 定义参数
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "搜索关键词"
            },
            "k": {
                "type": "integer",
                "description": "返回数量",
                "default": 5
            }
        },
        "required": ["query"]               # 必填参数
    }
}
```

**关键代码解读**：

```python
# 工具调用循环 — Agent 的核心机制
while response.stop_reason == "tool_use":
    # 1. 提取 Claude 想调用的工具
    tool_use_block = next(
        block for block in response.content
        if block.type == "tool_use"
    )

    # 2. 执行工具（本地函数调用）
    tool_result = self._execute_tool(tool_name, tool_input)

    # 3. 把工具结果作为新消息发回给 Claude
    self.conversation_history.append(...)

    # 4. Claude 继续思考（可能再次调用工具，或给出最终回答）
    response = self.client.messages.create(...)
```

**学习要点**：
- Agent 的核心是"循环"：调用 → 判断 → 执行 → 再调用
- 工具的 `description` 非常重要，AI 依赖它决定何时调用
- `conversation_history` 保持了完整的对话上下文

---

### 5.5 main.py — 命令行入口

**作用**：提供传统的命令行交互界面（CLI），适合在终端中直接使用。

**职责**：
1. 设置 Python 路径和工作目录
2. 加载环境变量
3. 初始化 Agent
4. 运行交互循环（读取输入 → 调用 Agent → 显示结果）

---

### 5.6 app.py — Gradio Web UI 入口

**作用**：提供基于浏览器的图形化聊天界面，用户体验更友好。

**核心逻辑**：

```python
import gradio as gr
from src.agent import QuestionBankAgent

agent = None

def initialize_agent():
    global agent
    if agent is None:
        agent = QuestionBankAgent()
    return agent

def respond(message, history):
    a = initialize_agent()
    response = a.chat(message)
    return response

with gr.Blocks(title="RAG 题库问答系统", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# RAG + Agent 题库问答系统")
    chatbot = gr.ChatInterface(
        fn=respond,
        examples=["帮我找 5 道关于 Biology 的题目", ...],
    )

demo.launch(server_name="0.0.0.0", server_port=7860)
```

**关键设计**：
- 使用 `gr.ChatInterface` 自动管理对话历史和 UI
- `respond` 函数只需接收消息、返回回复，Gradio 处理其余一切
- Agent 采用惰性初始化，首次请求时创建（避免导入时阻塞）
- 预置示例问题，用户点击即可发送，降低使用门槛

**学习要点**：
- Gradio 是 Python 生态中最简单的 AI 应用 UI 框架
- `ChatInterface` 是专为对话型应用设计的高级组件
- 与命令行入口 `main.py` 共享同一个 `agent.py` 核心逻辑，体现了关注点分离

---

## 六、数据统计概览

```
总题目数: 133,496 条

按数据源分布:
  云优学:    91,965 (68.9%)
  华课网校:  25,782 (19.3%)
  ck12:      14,210 (10.6%)
  圆梦图库:     887 (0.7%)
  studyrate:    652 (0.5%)

按题型分布:
  单选题:    116,111 (87.0%)
  简答题:     14,210 (10.6%)
  判断题:      1,149 (0.9%)
  多选题:        975 (0.7%)
  案例分析题:    164 (0.1%)

按语言分布:
  中文: 113,470 (85.0%)
  英文:  13,970 (10.5%)
  多语言: 6,056 (4.5%)
```

---

## 七、技术栈一览

| 技术 | 用途 | 为什么选它 |
|------|------|-----------|
| Python | 编程语言 | AI/ML 生态最丰富 |
| Anthropic SDK | 调用 Claude API | 官方 SDK，支持 Tool Use |
| model2vec | 文本语义向量化 | 纯 numpy 实现，无需 GPU/PyTorch，速度极快 |
| Gradio | Web UI 界面 | 几十行代码即可构建聊天界面，天然适配问答场景 |
| python-dotenv | 环境变量管理 | 保护 API Key 等敏感信息 |
| tqdm | 进度条 | 数据处理时显示进度 |
| numpy | 数值计算 | 向量和矩阵运算基础库 |

**为什么选 model2vec？**
- 纯 numpy 实现，不依赖 PyTorch，兼容最新版 Python（3.14+）
- 模型体积小（~30MB），下载快，启动快
- 13 万条数据编码仅需 ~30 秒（CPU），比 sentence-transformers 快得多
- 能理解语义相似度（"光合作用" ≈ "植物利用阳光制造养分"）
- 完全本地运行，无需 API Key 和网络（模型下载一次后缓存在本地）

**为什么选 Gradio 做 Web UI？**
- 与聊天型 Agent 天然适配，自带 `ChatInterface` 组件
- 代码量极少，只需将 `agent.chat()` 包一层即可
- 内置 Markdown 渲染、对话历史管理、示例问题按钮
- 可一键部署到 Hugging Face Spaces 等平台

---

## 八、运行流程详解

### 8.1 首次使用

```bash
# 第 1 步: 安装依赖
pip install -r requirements.txt

# 第 2 步: 配置 API Key
# 编辑 .env 文件，填入 ANTHROPIC_API_KEY

# 第 3 步: 加载数据（如果 data/processed/ 下没有数据）
python src/data_loader.py

# 第 4 步: 启动系统（二选一）
python src/main.py     # 命令行模式
python app.py          # Web UI 模式（浏览器打开 http://localhost:7860）
```

### 8.2 程序启动过程

**命令行模式 (main.py)**：
```
启动 main.py
    │
    ├─ 1. 设置 Python 路径
    ├─ 2. 加载 .env 环境变量
    ├─ 3. 创建 QuestionBankAgent 实例
    │       ├─ 3a. 创建 VectorStoreManager
    │       │       ├─ 加载 all_questions.json（13万条）
    │       │       └─ 加载/构建 Embedding 索引
    │       ├─ 3b. 初始化 Anthropic 客户端
    │       └─ 3c. 定义 4 个工具
    ├─ 4. 显示欢迎信息
    └─ 5. 进入交互循环
            ├─ 读取用户输入
            ├─ 输入验证
            ├─ 调用 agent.chat()
            │     ├─ 发送到 Claude API
            │     ├─ [循环] 处理工具调用
            │     └─ 返回最终文本
            └─ 显示回复
```

**Web UI 模式 (app.py)**：
```
启动 app.py
    │
    ├─ 1. 设置 Python 路径，加载 .env
    ├─ 2. 初始化 Agent（同上 3a-3c）
    ├─ 3. 构建 Gradio 界面
    │       ├─ 标题和说明文本
    │       ├─ ChatInterface 聊天组件
    │       └─ 预置示例问题
    └─ 4. 启动 Web 服务器
            ├─ 默认监听 0.0.0.0:7860
            └─ 浏览器打开 http://localhost:7860
                  ├─ 用户在网页输入问题
                  ├─ 调用 respond() → agent.chat()
                  └─ 结果渲染到聊天界面
```

### 8.3 一次完整的问答过程

假设用户输入: **"帮我找 3 道关于光合作用的题目"**

```
Step 1: main.py 接收输入，传给 agent.chat()

Step 2: Agent 发送消息给 Claude API
        消息内容: "帮我找 3 道关于光合作用的题目"
        附带: 4 个可用工具的定义

Step 3: Claude 返回:
        stop_reason = "tool_use"
        工具调用 = search_questions(query="光合作用", k=3)

Step 4: Agent 执行工具:
        vector_store.search("光合作用", k=3)
        → 使用 sentence-transformers 将 "光合作用" 编码为 384 维向量
        → 计算与 133,496 道题目向量的余弦相似度
        → 返回语义最相关的 3 道题

Step 5: Agent 把工具结果发回 Claude
        "这是检索到的 3 道题目:
         题目1: xxx (科目: Biology, 来源: ck12)
         题目2: xxx ...
         题目3: xxx ..."

Step 6: Claude 返回:
        stop_reason = "end_turn"
        文本 = "找到了3道关于光合作用的题目，以下是详细内容..."

Step 7: Agent 返回文本给 main.py，显示给用户
```

---

## 九、关键设计决策

### 9.1 为什么用本地 Embedding 而不是 API Embedding？

| 对比项 | 本地 model2vec | API (OpenAI Embedding) |
|--------|---------------|----------------------|
| 成本 | 免费 | 13万条约 $1-2 |
| 隐私 | 数据不出本地 | 需上传到第三方 |
| 速度 | 极快（30秒构建，毫秒级查询） | 每次查询有网络延迟 |
| 离线 | 支持（模型缓存后） | 不支持 |
| 依赖 | 纯 numpy，无 GPU 需求 | 仅需 API Key |
| Python 兼容 | 3.10+ 均可 | 不限 |

**本项目选择本地模型的原因**：免费、极快、离线可用、无 GPU 依赖，对题库检索场景完全够用。

### 9.2 为什么直接用 Anthropic SDK 而不是 LangChain？

- **简单直接**：直接调用 API，代码更清晰
- **更好的控制**：完全掌控工具调用循环
- **减少依赖**：LangChain 是重量级框架，本项目不需要
- **学习价值**：手写 Agent 循环有助于理解底层机制

### 9.3 为什么用 pickle 存储索引？

- Embedding 矩阵是 numpy 数组，pickle 可以完整保存
- 避免每次启动重新编码（虽然 model2vec 只需 30 秒，但对用户体验仍有影响）
- 加载已有索引只需 1-2 秒

---

## 十、学习路线建议

### 第 1 阶段：理解基础概念（1-2 天）

- [ ] 理解 RAG 的基本原理和应用场景
- [ ] 理解 Embedding（文本嵌入）的工作方式
- [ ] 理解余弦相似度的含义
- [ ] 理解 Agent 和 Tool Use 的概念

### 第 2 阶段：阅读代码（1-2 天）

建议阅读顺序：
1. `config.py` → 了解全局配置
2. `data_loader.py` → 理解数据流入
3. `vector_store.py` → 理解检索机制
4. `agent.py` → 理解 Agent 核心
5. `main.py` → 理解程序入口

### 第 3 阶段：动手实验（2-3 天）

- [ ] 运行程序，尝试不同类型的查询
- [ ] 修改 `TOP_K` 参数，观察结果变化
- [ ] 添加一个新工具（如按难度筛选）
- [ ] 修改 system_prompt，观察 Agent 行为变化

### 第 4 阶段：进阶扩展（按需）

- [x] ~~将 TF-IDF 替换为深度学习 Embedding~~ ✔ 已实现（model2vec）
- [x] ~~添加 Web UI 界面~~ ✔ 已实现（Gradio）
- [ ] 实现多轮对话记忆管理
- [ ] 部署为 API 服务
- [ ] 支持流式输出（逐字显示回答）
- [ ] 引入 FAISS 加速大规模向量检索
- [ ] 升级到 sentence-transformers（更强的语义理解，需 PyTorch 环境）

---

## 十一、常见问题

### Q1: 为什么有些题目检索不到？
Embedding 模型能理解语义相似度，但仍有局限：如果查询的概念在题库中确实不存在相关内容，或者用户的描述太模糊，检索结果可能不理想。可以尝试换一种表述或使用更具体的关键词。

### Q2: Agent 最多调用多少次工具？
理论上没有硬性限制，但本项目中 Claude 通常只调用 1-2 次工具就能回答问题。如果持续调用工具可能意味着 prompt 设计有问题。

### Q3: 为什么需要 conversation_history？
Claude API 是无状态的。每次请求都需要把完整的对话历史发过去，模型才知道上下文。`conversation_history` 就是维护这个上下文。

### Q4: 什么是 stop_reason？
Claude API 返回的响应中包含 `stop_reason` 字段：
- `"end_turn"` → 模型认为回答完成了
- `"tool_use"` → 模型想调用一个工具，等你返回结果

### Q5: .env 文件为什么不能提交到 Git？
`.env` 文件包含 API Key 等机密信息。如果提交到 GitHub，任何人都能看到并滥用你的 Key，可能产生大量费用。

---

## 十二、扩展阅读

### 官方文档
- [Anthropic Claude API 文档](https://docs.anthropic.com)
- [Claude Tool Use 指南](https://docs.anthropic.com/en/docs/build-with-claude/tool-use)
- [model2vec 文档](https://github.com/MinishLab/model2vec)
- [Gradio 文档](https://www.gradio.app/docs)

### 相关概念
- **向量数据库**：专门存储和检索向量的数据库（如 Pinecone、Milvus、Chroma）
- **Embedding**：将文本映射到高维空间的技术
- **Prompt Engineering**：设计有效提示词的技术
- **Function Calling**：大模型调用外部函数的能力（OpenAI 的叫法）

### 进阶方向
- **多模态 RAG**：支持图片、音频等多种数据类型
- **Agent 框架**：LangChain、LlamaIndex、CrewAI
- **评估方法**：如何衡量 RAG 系统的准确性和完整性

---

## 十三、总结

本项目是一个完整的 RAG + Agent 实现，覆盖了从数据处理到智能问答的全流程：

```
数据清洗 → 向量索引 → 智能检索 → AI 生成回答 → 双端展示（CLI / Web UI）
```

**核心学习收获**：
1. **RAG 不是魔法**：本质就是"先查后答"，关键在于检索质量
2. **Agent 是循环**：调用 API → 判断是否需要工具 → 执行 → 再调用
3. **工具描述很重要**：AI 根据描述决定何时调用什么工具
4. **数据质量决定上限**：再好的模型也无法从垃圾数据中提取有价值的信息
5. **关注点分离**：核心逻辑（agent.py）与展示层（main.py / app.py）分离，一套后端支撑多种前端

这是一个非常好的入门项目，建议在理解整体架构后，尝试修改和扩展功能来加深理解。
