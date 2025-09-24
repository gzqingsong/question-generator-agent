# 智能出题智能体 API 文档

本文件描述项目的核心数据模型、Python 接口与 CLI 使用方法，便于集成与二次开发。

## 数据模型

### KnowledgePoint
```json
{
  "name": "知识点名称",
  "description": "知识点详细描述",
  "difficulty_level": 5,
  "cognitive_level": "应用"
}
```
- difficulty_level: 1-10 整数
- cognitive_level: 记忆/理解/应用/分析/评价/创造

### GenerationConfig
```json
{
  "question_type": "选择题",
  "difficulty": "中等",   
  "count": 5,
  "language": "中文",
  "format_spec": {
    "include_explanation": true,
    "options_count": 4
  },
  "kb_top_k": 0
}
```
- question_type: 选择题/填空题/解答题/判断题/计算题
- difficulty: “容易/中等/困难” 或 1-10（字符串或数字均可）
- count: 1-10
- kb_top_k: 基于知识库检索并附加到描述的片段数（0 表示不使用）

### GenerationOutput
```json
{
  "questions": [
    {
      "id": "uuid",
      "type": "选择题",
      "stem": "题目题干",
      "options": ["A", "B", "C", "D"],
      "correct_answer": "A",
      "explanation": "解析",
      "difficulty": 5,
      "cognitive_level": "应用",
      "knowledge_points": ["知识点1"],
      "quality_score": 0.95
    }
  ],
  "metadata": {
    "generated_count": 10,
    "valid_count": 10,
    "average_quality": 0.92,
    "generation_time": "2024-01-20T10:30:00Z"
  }
}
```

## Python 接口

### 初始化与知识库
```python
from iqg import QuestionGenerator
from iqg.kb import SimpleKnowledgeBase

qg = QuestionGenerator(seed=42)
kb = SimpleKnowledgeBase()
kb.ingest_paths(["/path/to/book.txt", "/path/to/book.pdf"])  # 可选
qg.attach_knowledge_base(kb)
```

### 生成题目
```python
knowledge_point = {
    "name": "数学-一元一次方程",
    "description": "解 ax+b=c 的基本方法与步骤",
    "difficulty_level": 5,
    "cognitive_level": "应用",
}
config = {
    "question_type": "选择题",
    "difficulty": "中等",
    "count": 5,
    "language": "中文",
    "format_spec": {"include_explanation": True, "options_count": 4},
    "kb_top_k": 2,
}
output = qg.generate_questions(knowledge_point, config)
```
- 若附加了 KB 且 `kb_top_k>0`，系统会在生成前从 KB 中检索与 `name+description` 匹配度最高的片段，并临时拼接到知识点描述中（不修改原始输入对象）。

### 单题质检
```python
result = qg.validate_question(question_dict, knowledge_point)
```

### 难度调整
```python
adjusted = qg.adjust_difficulty(question_dict, target_difficulty=7)
```

## CLI 接口
```bash
python3 cli.py \
  --name 数学-一元一次方程 \
  --desc "解一元一次方程 ax+b=c 的基本方法与步骤" \
  --kp_difpython cli.py \  --name 数学-一元一次方程ficulty 5 \
  --cognitive 应用 \
  --qtype 选择题 \
  --difficulty 中等 \
  --count 5 \
  --language 中文 \
  --include_explanation \
  --kb_paths ./kb/book.txt ./kb/book.pdf \
  --kb_top_k 2
```
- `--kb_paths`：支持 `.txt/.md/.pdf`（PDF 提取依赖 PyPDF2，未安装则跳过 PDF）
- `--kb_top_k`：附加到描述的检索片段数，默认 0（不使用）

## 错误与返回码
- 参数校验失败：抛出 `ValueError`（Python）；CLI 非 0 退出码。
- 题目质量未达标：该题会被过滤，不影响整体 JSON 输出格式。
- PDF 解析失败：静默跳过该文件，不中断流程。

## 版本与扩展
- 可替换更强的检索（TF-IDF/BM25/向量召回），或引入 RAG 与大模型生成。
- 可对不同学科/年级建立命名空间式 KB。