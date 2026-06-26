"""Gradio Web UI for RAG + Agent 题库问答系统"""
import sys
from pathlib import Path

project_root = Path(__file__).parent
sys.path.append(str(project_root))
sys.path.append(str(project_root / "src"))

import os
os.chdir(project_root)

from dotenv import load_dotenv
load_dotenv(dotenv_path=project_root / ".env", override=True)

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


def clear_history():
    global agent
    if agent:
        agent.conversation_history = []


with gr.Blocks(title="RAG 题库问答系统", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# RAG + Agent 题库问答系统")
    gr.Markdown("基于向量检索和 Claude 的智能题库问答，支持按科目、题型筛选题目。")

    chatbot = gr.ChatInterface(
        fn=respond,
        examples=[
            "帮我找 5 道关于 Biology 的题目",
            "有哪些单选题？",
            "显示题库统计信息",
            "什么是光合作用？帮我找相关题目",
        ],
        chatbot=gr.Chatbot(height=500),
    )

if __name__ == "__main__":
    print("正在初始化 Agent...")
    initialize_agent()
    print("启动 Web UI...")
    demo.launch(server_name="0.0.0.0", server_port=7860)
