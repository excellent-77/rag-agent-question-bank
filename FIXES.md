# 修复与改进记录

## 更新时间
2026-06-08

---

## 历史修复

### ✅ 1. 统一环境变量加载方式
- **问题**: agent.py 使用手动解析 .env 文件
- **修复**: 改用 python-dotenv 标准库

### ✅ 2. 清理未使用的依赖
- **移除**: langchain, chromadb, pandas
- **当前依赖**: anthropic, model2vec, python-dotenv, tqdm, numpy, gradio

### ✅ 3. 添加输入验证
- 用户输入长度限制（最大1000字符）
- main.py 和 agent.py 双层验证

### ✅ 4. 增强错误处理
- API 调用超时控制（30秒）
- 异常捕获和友好提示

### ✅ 5. 安全保护
- .gitignore 正确配置（保护 .env、vector_db、缓存文件）

---

## 架构升级

### ✅ 6. TF-IDF 替换为 Embedding
- **之前**: scikit-learn TF-IDF（关键词匹配）
- **之后**: model2vec potion-base-8M（语义检索）
- **效果**: 支持语义理解，如 "植物造氧" 能匹配到 "光合作用" 相关题目
- **性能**: 13万条索引构建仅需 ~30 秒，内存从 ~700MB 降至 ~300MB

### ✅ 7. 添加 Web UI
- **技术**: Gradio ChatInterface
- **文件**: app.py + start_web.bat
- **功能**: 浏览器聊天界面，预置示例问题，Markdown 渲染

---

## 当前系统状态

| 项目 | 状态 |
|------|------|
| 数据 | 133,496 条题目 |
| 索引 | Embedding (256维, model2vec) |
| 界面 | CLI + Web UI |
| 依赖 | 6 个核心包 |
| 内存 | ~300MB |
| 启动 | ~2-3 秒 |

---

## 后续改进方向

- [ ] 多轮对话记忆管理
- [ ] 流式输出（逐字显示）
- [ ] 部署为 API 服务
- [ ] 引入 FAISS 加速大规模检索
- [ ] 升级到 sentence-transformers（更强语义理解，需 PyTorch）

---

*更新时间: 2026-06-08*
