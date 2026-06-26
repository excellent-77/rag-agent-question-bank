"""测试 dotenv 加载"""
from pathlib import Path
from dotenv import load_dotenv
import os

project_root = Path(__file__).parent
env_path = project_root / ".env"

print(f"[INFO] 加载 .env 文件: {env_path}")
print(f"[INFO] 文件是否存在: {env_path.exists()}")

load_dotenv(dotenv_path=env_path, override=True)

api_key = os.getenv("ANTHROPIC_API_KEY", "")
base_url = os.getenv("ANTHROPIC_BASE_URL", "")

print(f"\n[OK] dotenv 加载成功!")
print(f"[INFO] ANTHROPIC_API_KEY: {api_key[:30]}..." if api_key else "[WARN] ANTHROPIC_API_KEY 未设置")
print(f"[INFO] ANTHROPIC_BASE_URL: {base_url}")
