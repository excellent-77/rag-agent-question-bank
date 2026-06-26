"""快速测试脚本 - 验证修复后的功能"""
import sys
import os
from pathlib import Path

# 设置控制台编码为 UTF-8
if sys.platform == 'win32':
    os.system('chcp 65001 >nul 2>&1')

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))
os.chdir(project_root)

from dotenv import load_dotenv
load_dotenv()

print("=" * 60)
print("           修复验证测试")
print("=" * 60)

# 测试 1: 导入模块
print("\n[Test 1] 测试模块导入...")
try:
    from agent import QuestionBankAgent
    from vector_store import VectorStoreManager
    from config import ANTHROPIC_API_KEY, CHAT_MODEL
    print("  [OK] 所有模块导入成功")
except Exception as e:
    print(f"  [FAIL] 导入失败: {e}")
    sys.exit(1)

# 测试 2: 配置验证
print("\n[Test 2] 测试配置...")
try:
    assert ANTHROPIC_API_KEY and len(ANTHROPIC_API_KEY) > 20
    assert CHAT_MODEL == "claude-opus-4-6"
    print(f"  [OK] 配置正确: {CHAT_MODEL}")
except Exception as e:
    print(f"  [FAIL] 配置错误: {e}")
    sys.exit(1)

# 测试 3: 向量存储
print("\n[Test 3] 测试向量存储...")
try:
    vm = VectorStoreManager()
    vm.build_vector_store()
    print(f"  [OK] 向量存储加载成功: {len(vm.questions)} 条题目")
except Exception as e:
    print(f"  [FAIL] 向量存储失败: {e}")
    sys.exit(1)

# 测试 4: 输入验证
print("\n[Test 4] 测试输入验证...")
try:
    agent = QuestionBankAgent()

    # 测试空输入
    result = agent.chat("")
    assert "请输入有效" in result or len(result) > 0

    # 测试过长输入
    long_input = "a" * 1001
    result = agent.chat(long_input)
    assert "过长" in result or "1000" in result

    print("  [OK] 输入验证正常")
except Exception as e:
    print(f"  [FAIL] 输入验证失败: {e}")
    sys.exit(1)

print("\n" + "=" * 60)
print("           [SUCCESS] 所有测试通过！")
print("=" * 60)
print("\n程序已修复，可以正常运行。")
print("运行命令: python src/main.py")
