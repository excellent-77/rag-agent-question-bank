"""数据加载和预处理模块"""
import json
import sys
from pathlib import Path
from typing import List, Dict
from tqdm import tqdm

sys.path.append(str(Path(__file__).parent.parent))
from config import SOURCES_DIR, PROCESSED_DIR, DATA_SOURCES


class QuestionBankLoader:
    """题库数据加载器"""

    def __init__(self):
        self.sources_dir = SOURCES_DIR
        self.processed_dir = PROCESSED_DIR

    def load_json_file(self, file_path: Path) -> List[Dict]:
        """加载单个 JSON 或 JSONL 文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                # 先尝试作为标准 JSON 加载
                content = f.read()
                try:
                    data = json.loads(content)
                    if isinstance(data, list):
                        return data
                    else:
                        return [data]
                except json.JSONDecodeError:
                    # 如果失败，尝试作为 JSONL 加载
                    data = []
                    for line in content.strip().split('\n'):
                        if line.strip():
                            try:
                                data.append(json.loads(line))
                            except json.JSONDecodeError as e:
                                print(f"  跳过无效行: {line[:50]}...")
                                continue
                    return data
        except Exception as e:
            print(f"加载文件失败 {file_path}: {e}")
            return []

    def clean_question(self, question: Dict) -> Dict:
        """清洗和标准化单条题目数据"""
        cleaned = {
            'id': question.get('md5', question.get('original_id', '')),
            'question': question.get('input', '').strip(),
            'answer': question.get('original_answer', '').strip(),
            'analysis': question.get('analyse', '').strip(),
            'subject': question.get('subject', '').strip(),
            'section': question.get('section', '').strip(),
            'stage': question.get('stage', '').strip(),
            'modality': question.get('modality', '单模'),
            'data_source': question.get('data_source', ''),
            'language': question.get('language', 'en'),
            'url': question.get('url', ''),
        }

        # 过滤掉问题为空的数据
        if not cleaned['question']:
            return None

        return cleaned

    def process_all_sources(self) -> List[Dict]:
        """处理所有数据源"""
        all_questions = []

        print("开始加载数据源...")
        for filename, source_name in DATA_SOURCES.items():
            file_path = self.sources_dir / filename
            if not file_path.exists():
                print(f"[WARN] 文件不存在: {filename}")
                continue

            print(f"\n处理: {filename}")
            raw_data = self.load_json_file(file_path)
            print(f"  原始数据量: {len(raw_data)}")

            # 清洗数据
            cleaned = []
            for item in tqdm(raw_data, desc=f"  清洗中"):
                clean_item = self.clean_question(item)
                if clean_item:
                    cleaned.append(clean_item)

            print(f"  清洗后数量: {len(cleaned)}")
            all_questions.extend(cleaned)

            # 保存单个数据源的清洗结果
            output_path = self.processed_dir / f"{source_name}_cleaned.json"
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(cleaned, f, ensure_ascii=False, indent=2)

        print(f"\n[SUCCESS] 总题目数: {len(all_questions)}")

        # 保存合并后的数据
        merged_path = self.processed_dir / "all_questions.json"
        print(f"正在保存合并数据到: {merged_path}")
        with open(merged_path, 'w', encoding='utf-8') as f:
            json.dump(all_questions, f, ensure_ascii=False, indent=2)
        print(f"[SUCCESS] 数据已保存")

        return all_questions

    def get_statistics(self, questions: List[Dict]) -> Dict:
        """统计数据信息"""
        stats = {
            'total': len(questions),
            'by_source': {},
            'by_subject': {},
            'by_section': {},
            'by_modality': {},
            'by_language': {}
        }

        for q in questions:
            # 按数据源统计
            source = q.get('data_source', 'unknown')
            stats['by_source'][source] = stats['by_source'].get(source, 0) + 1

            # 按科目统计
            subject = q.get('subject', 'unknown')
            stats['by_subject'][subject] = stats['by_subject'].get(subject, 0) + 1

            # 按题型统计
            section = q.get('section', 'unknown')
            stats['by_section'][section] = stats['by_section'].get(section, 0) + 1

            # 按模态统计
            modality = q.get('modality', 'unknown')
            stats['by_modality'][modality] = stats['by_modality'].get(modality, 0) + 1

            # 按语言统计
            language = q.get('language', 'unknown')
            stats['by_language'][language] = stats['by_language'].get(language, 0) + 1

        return stats

    def print_statistics(self, stats: Dict):
        """打印统计信息"""
        print("\n" + "="*50)
        print("数据统计")
        print("="*50)
        print(f"总题目数: {stats['total']}")

        print(f"\n按数据源分布:")
        for source, count in sorted(stats['by_source'].items(), key=lambda x: x[1], reverse=True):
            print(f"  {source}: {count}")

        print(f"\n按科目分布 (Top 10):")
        for subject, count in sorted(stats['by_subject'].items(), key=lambda x: x[1], reverse=True)[:10]:
            print(f"  {subject}: {count}")

        print(f"\n按题型分布:")
        for section, count in sorted(stats['by_section'].items(), key=lambda x: x[1], reverse=True):
            print(f"  {section}: {count}")

        print(f"\n按模态分布:")
        for modality, count in stats['by_modality'].items():
            print(f"  {modality}: {count}")

        print(f"\n按语言分布:")
        for language, count in stats['by_language'].items():
            print(f"  {language}: {count}")


def main():
    """主函数"""
    loader = QuestionBankLoader()

    # 加载和清洗数据
    questions = loader.process_all_sources()

    # 统计信息
    stats = loader.get_statistics(questions)
    loader.print_statistics(stats)

    # 保存统计信息
    stats_path = PROCESSED_DIR / "statistics.json"
    with open(stats_path, 'w', encoding='utf-8') as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
