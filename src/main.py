"""主程序入口"""
import sys
import os
from pathlib import Path

# 确保项目根目录在 path 中
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))
sys.path.append(str(project_root / "src"))
os.chdir(project_root)

# 加载 .env 文件
from dotenv import load_dotenv
load_dotenv(dotenv_path=project_root / ".env", override=True)

from agent import QuestionBankAgent


def main():
    """交互式问答系统"""
    print("=" * 60)
    print("      RAG + Agent 题库问答系统")
    print("=" * 60)
    print("\n正在初始化系统...")

    try:
        agent = QuestionBankAgent()
        print("[OK] 系统初始化完成!\n")

        print("使用说明:")
        print("  - 输入问题或指令, 如 '帮我找 5 道生物学题目'")
        print("  - 输入 'quit' 或 'exit' 退出系统")
        print("  - 输入 'stats' 查看题库统计信息\n")

        # 交互循环
        while True:
            try:
                user_input = input("You: ").strip()

                if not user_input:
                    continue

                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("\nBye!")
                    break

                # 输入长度验证
                if len(user_input) > 1000:
                    print("[WARN] 输入过长（最大1000字符），请缩短输入。\n")
                    continue

                if user_input.lower() == 'stats':
                    user_input = "显示题库统计信息"

                print("\n[Thinking...]\n")
                response = agent.chat(user_input)
                print(f"\nAgent: {response}\n")
                print("-" * 60)

            except KeyboardInterrupt:
                print("\n\nBye!")
                break
            except Exception as e:
                print(f"\n[ERROR] {e}\n")
                continue

    except Exception as e:
        print(f"\n[ERROR] 初始化失败: {e}")
        print("\n请检查:")
        print("  1. 是否已运行 python src/data_loader.py 加载数据")
        print("  2. 是否已在 .env 中配置 API Key")
        print("  3. 是否已安装所有依赖 pip install -r requirements.txt")
        return


if __name__ == "__main__":
    main()
