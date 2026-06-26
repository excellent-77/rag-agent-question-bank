"""测试配置"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

print("=" * 50)
print("测试配置")
print("=" * 50)

# 测试环境变量加载
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("[OK] .env 文件加载成功")
except ImportError:
    print("[ERROR] python-dotenv 未安装")
    sys.exit(1)

# 测试配置
try:
    from config import ANTHROPIC_API_KEY, ANTHROPIC_BASE_URL, CHAT_MODEL
    print(f"[OK] Claude 模型: {CHAT_MODEL}")
    print(f"[OK] API Key: {ANTHROPIC_API_KEY[:20]}...")
    print(f"[OK] Base URL: {ANTHROPIC_BASE_URL}")
except Exception as e:
    print(f"[ERROR] 配置加载失败: {e}")
    sys.exit(1)

# 测试数据
try:
    import json
    from config import PROCESSED_DIR
    data_path = PROCESSED_DIR / "all_questions.json"
    with open(data_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print(f"[OK] 数据文件: {len(data)} 条题目")
except Exception as e:
    print(f"[ERROR] 数据文件读取失败: {e}")
    sys.exit(1)

print("\n" + "=" * 50)
print("配置检查完成！")
print("=" * 50)
