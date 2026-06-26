"""向量存储和检索模块 - 使用 model2vec 静态 Embedding"""
import json
import pickle
import sys
from pathlib import Path
from typing import List, Dict, Optional
import numpy as np
from model2vec import StaticModel

sys.path.append(str(Path(__file__).parent.parent))
from config import VECTOR_DB_DIR, PROCESSED_DIR, TOP_K

EMBEDDING_MODEL = "minishlab/potion-base-8M"


class VectorStoreManager:
    """向量数据库管理器 - 基于 Embedding + 余弦相似度"""

    def __init__(self):
        self.model = None
        self.embeddings = None
        self.questions = []
        self.index_path = VECTOR_DB_DIR / "embedding_index.pkl"

    def _get_model(self) -> StaticModel:
        if self.model is None:
            self.model = StaticModel.from_pretrained(EMBEDDING_MODEL)
        return self.model

    def load_questions(self) -> List[Dict]:
        """加载处理后的题目数据"""
        data_path = PROCESSED_DIR / "all_questions.json"
        if not data_path.exists():
            raise FileNotFoundError(f"数据文件不存在: {data_path}")

        with open(data_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def build_vector_store(self, force_rebuild: bool = False):
        """构建 Embedding 索引"""
        if not force_rebuild and self.index_path.exists():
            print("加载已有索引...")
            with open(self.index_path, 'rb') as f:
                data = pickle.load(f)
                self.embeddings = data['embeddings']
                self.questions = data['questions']
            print(f"已加载索引: {len(self.questions)} 条数据")
            return

        self.questions = self.load_questions()
        print(f"加载了 {len(self.questions)} 条题目")

        documents = []
        for q in self.questions:
            content = q['question']
            if q.get('answer'):
                content += " " + q['answer']
            if q.get('subject'):
                content += " " + q['subject']
            documents.append(content)

        print(f"构建 Embedding 索引（模型: {EMBEDDING_MODEL}）...")
        model = self._get_model()
        self.embeddings = model.encode(documents, show_progress_bar=True)

        norms = np.linalg.norm(self.embeddings, axis=1, keepdims=True)
        norms[norms == 0] = 1
        self.embeddings = self.embeddings / norms

        print("保存索引...")
        with open(self.index_path, 'wb') as f:
            pickle.dump({
                'embeddings': self.embeddings,
                'questions': self.questions,
            }, f)

        print(f"[OK] 索引构建完成: {len(self.questions)} 条, 向量维度: {self.embeddings.shape[1]}")

    def search(self, query: str, k: int = TOP_K, filter_dict: Optional[Dict] = None) -> List[Dict]:
        """检索相关题目"""
        if self.embeddings is None:
            raise ValueError("索引未初始化")

        if filter_dict:
            indices = []
            for i, q in enumerate(self.questions):
                match = all(q.get(key, '') == val for key, val in filter_dict.items())
                if match:
                    indices.append(i)
            if not indices:
                return []
            search_embeddings = self.embeddings[indices]
        else:
            indices = list(range(len(self.questions)))
            search_embeddings = self.embeddings

        model = self._get_model()
        query_vec = model.encode([query])
        query_vec = query_vec / np.linalg.norm(query_vec, axis=1, keepdims=True)

        similarities = (query_vec @ search_embeddings.T).flatten()

        top_indices = similarities.argsort()[-k:][::-1]

        output = []
        for idx in top_indices:
            real_idx = indices[idx]
            q = self.questions[real_idx]
            content = f"问题: {q['question']}"
            if q.get('answer'):
                content += f"\n答案: {q['answer']}"

            output.append({
                'content': content,
                'metadata': {
                    'subject': q.get('subject', ''),
                    'section': q.get('section', ''),
                    'stage': q.get('stage', ''),
                    'data_source': q.get('data_source', ''),
                    'language': q.get('language', 'en'),
                },
                'id': q.get('id', ''),
                'score': float(similarities[idx])
            })
        return output

    def search_by_subject(self, subject: str, k: int = TOP_K) -> List[Dict]:
        """按科目检索"""
        return self.search(subject, k=k, filter_dict={"subject": subject})

    def search_by_section(self, section: str, k: int = TOP_K) -> List[Dict]:
        """按题型检索"""
        return self.search(section, k=k, filter_dict={"section": section})


def main():
    """测试向量存储"""
    manager = VectorStoreManager()
    manager.build_vector_store(force_rebuild=True)

    print("\n" + "="*50)
    print("Test search")
    print("="*50)

    query = "gymnosperm plant biology"
    print(f"\nQuery: {query}")
    results = manager.search(query, k=3)

    for i, result in enumerate(results, 1):
        print(f"\nResult {i} (score: {result['score']:.4f}):")
        print(f"Content: {result['content'][:200]}...")
        print(f"Subject: {result['metadata'].get('subject')}")
        print(f"Source: {result['metadata'].get('data_source')}")


if __name__ == "__main__":
    main()
