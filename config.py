"""配置文件"""
import os
from pathlib import Path

# 项目路径
BASE_DIR = Path(__file__).parent
SOURCES_DIR = BASE_DIR / "sources"
DATA_DIR = BASE_DIR / "data"
PROCESSED_DIR = DATA_DIR / "processed"
VECTOR_DB_DIR = BASE_DIR / "vector_db"

# 创建必要的目录
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)

# API 配置
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "your-anthropic-api-key-here")
ANTHROPIC_BASE_URL = os.getenv("ANTHROPIC_BASE_URL", None)
# Embedding 使用本地 HuggingFace 模型，无需 API Key

# 模型配置
CHAT_MODEL = "claude-opus-4-6"  # 使用 Claude Opus 4.6

# 向量数据库配置
COLLECTION_NAME = "question_bank"

# 检索配置
TOP_K = 5  # 默认检索条数
SIMILARITY_THRESHOLD = 0.7  # 相似度阈值

# 数据源映射
DATA_SOURCES = {
    "ck12.json": "ck12",
    "studyrate.json": "studyrate",
    "云优学.json": "云优学",
    "华课网校.json": "华课网校",
    "圆梦图库.json": "圆梦图库"
}
