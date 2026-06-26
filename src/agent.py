"""Agent 工具和逻辑模块 - 使用 Anthropic SDK 直接实现"""
import json
import sys
from pathlib import Path
from typing import List, Dict
from anthropic import Anthropic

sys.path.append(str(Path(__file__).parent.parent))
from config import ANTHROPIC_API_KEY, ANTHROPIC_BASE_URL, CHAT_MODEL, PROCESSED_DIR
from vector_store import VectorStoreManager


class QuestionBankAgent:
    """题库问答 Agent - 使用 Claude + 工具调用"""

    def __init__(self):
        # 初始化向量存储
        self.vector_manager = VectorStoreManager()
        self.vector_manager.build_vector_store()

        # 初始化 Anthropic 客户端
        client_params = {"api_key": ANTHROPIC_API_KEY}
        if ANTHROPIC_BASE_URL:
            client_params["base_url"] = ANTHROPIC_BASE_URL

        self.client = Anthropic(**client_params)
        self.conversation_history = []

        # 定义工具
        self.tools = self._define_tools()

    def _define_tools(self) -> List[Dict]:
        """定义 Agent 可用的工具（Claude Tool Use 格式）"""
        return [
            {
                "name": "search_questions",
                "description": "根据关键词或问题描述检索相关题目。适合查找特定主题或概念相关的题目。",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "搜索关键词或问题描述"
                        },
                        "k": {
                            "type": "integer",
                            "description": "返回结果数量，默认5",
                            "default": 5
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "search_by_subject",
                "description": "按科目检索题目。参数应为科目名称，如 Biology, Physics 等",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "subject": {
                            "type": "string",
                            "description": "科目名称"
                        },
                        "k": {
                            "type": "integer",
                            "description": "返回数量",
                            "default": 5
                        }
                    },
                    "required": ["subject"]
                }
            },
            {
                "name": "search_by_section",
                "description": "按题型检索题目。参数应为题型，如: 单选题, 简答题, 多选题",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "section": {
                            "type": "string",
                            "description": "题型名称"
                        },
                        "k": {
                            "type": "integer",
                            "description": "返回数量",
                            "default": 5
                        }
                    },
                    "required": ["section"]
                }
            },
            {
                "name": "get_statistics",
                "description": "获取题库统计信息，包括总题目数、科目分布、题型分布等",
                "input_schema": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
        ]

    def _execute_tool(self, tool_name: str, tool_input: Dict) -> str:
        """执行工具调用"""
        if tool_name == "search_questions":
            results = self.vector_manager.search(
                tool_input["query"],
                k=tool_input.get("k", 5)
            )
            return self._format_results(results)

        elif tool_name == "search_by_subject":
            results = self.vector_manager.search_by_subject(
                tool_input["subject"],
                k=tool_input.get("k", 5)
            )
            return self._format_results(results)

        elif tool_name == "search_by_section":
            results = self.vector_manager.search_by_section(
                tool_input["section"],
                k=tool_input.get("k", 5)
            )
            return self._format_results(results)

        elif tool_name == "get_statistics":
            return self._get_statistics()

        return "Unknown tool"

    def _format_results(self, results: List[Dict]) -> str:
        """格式化检索结果"""
        if not results:
            return "没有找到相关题目"

        output = []
        for i, r in enumerate(results, 1):
            output.append(f"\n--- 题目 {i} ---")
            output.append(r['content'])
            output.append(f"科目: {r['metadata'].get('subject', 'N/A')}")
            output.append(f"题型: {r['metadata'].get('section', 'N/A')}")
            output.append(f"来源: {r['metadata'].get('data_source', 'N/A')}")
            if r.get('score'):
                output.append(f"相关度: {r['score']:.2f}")

        return "\n".join(output)

    def _get_statistics(self) -> str:
        """获取统计信息"""
        stats_path = PROCESSED_DIR / "statistics.json"
        if not stats_path.exists():
            return f"题库总题目数: {len(self.vector_manager.questions)}"

        with open(stats_path, 'r', encoding='utf-8') as f:
            stats = json.load(f)

        output = [f"题库总览: {stats['total']} 条题目\n"]

        output.append("数据源分布:")
        for source, count in sorted(stats.get('by_source', {}).items(), key=lambda x: x[1], reverse=True):
            output.append(f"  - {source}: {count}")

        output.append("\n题型分布:")
        for section, count in sorted(stats.get('by_section', {}).items(), key=lambda x: x[1], reverse=True)[:5]:
            output.append(f"  - {section}: {count}")

        return "\n".join(output)

    def chat(self, user_input: str) -> str:
        """与 Agent 对话"""
        # 输入验证
        if not user_input or not user_input.strip():
            return "请输入有效的问题"

        if len(user_input) > 1000:
            return "输入过长，请控制在1000字符以内"

        self.conversation_history.append({
            "role": "user",
            "content": user_input
        })

        system_prompt = """你是一个智能题库问答助手。你可以帮助用户：
1. 检索相关题目（使用 search_questions）
2. 按科目筛选题目（使用 search_by_subject）
3. 按题型筛选题目（使用 search_by_section）
4. 查看题库统计信息（使用 get_statistics）

在回答用户问题时，优先使用工具检索相关信息，基于检索结果提供详细解答。"""

        try:
            # 调用 Claude API（添加超时）
            response = self.client.messages.create(
                model=CHAT_MODEL,
                max_tokens=4096,
                system=system_prompt,
                tools=self.tools,
                messages=self.conversation_history,
                timeout=30.0
            )

            # 处理工具调用循环
            while response.stop_reason == "tool_use":
                # 提取工具调用
                tool_use_block = next(
                    block for block in response.content
                    if block.type == "tool_use"
                )

                tool_name = tool_use_block.name
                tool_input = tool_use_block.input
                print(f"  [Tool] {tool_name}({json.dumps(tool_input, ensure_ascii=False)})")

                # 执行工具
                tool_result = self._execute_tool(tool_name, tool_input)

                # 将 assistant 响应和工具结果加入历史
                self.conversation_history.append({
                    "role": "assistant",
                    "content": response.content
                })
                self.conversation_history.append({
                    "role": "user",
                    "content": [
                        {
                            "type": "tool_result",
                            "tool_use_id": tool_use_block.id,
                            "content": tool_result
                        }
                    ]
                })

                # 继续对话
                response = self.client.messages.create(
                    model=CHAT_MODEL,
                    max_tokens=4096,
                    system=system_prompt,
                    tools=self.tools,
                    messages=self.conversation_history,
                    timeout=30.0
                )

            # 提取最终文本回复
            final_text = ""
            for block in response.content:
                if hasattr(block, 'text'):
                    final_text += block.text

            self.conversation_history.append({
                "role": "assistant",
                "content": response.content
            })

            return final_text

        except Exception as e:
            error_msg = f"API 调用失败: {str(e)}"
            print(f"[ERROR] {error_msg}")
            return f"抱歉，遇到了一些问题：{error_msg}"


def main():
    """测试 Agent"""
    from dotenv import load_dotenv

    # 加载 .env 文件
    env_file = Path(__file__).parent.parent / ".env"
    load_dotenv(dotenv_path=env_file)

    print("初始化 Agent...")
    agent = QuestionBankAgent()

    test_queries = [
        "帮我找 3 道关于 Biology 的题目",
    ]

    for query in test_queries:
        print(f"\n{'='*50}")
        print(f"User: {query}")
        print("="*50)
        response = agent.chat(query)
        print(f"\nAgent: {response}")


if __name__ == "__main__":
    main()
