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
  }
}
```
- question_type: 选择题/填空题/解答题/判断题/计算题
- difficulty: “容易/中等/困难” 或 1-10（字符串或数字均可）
- count: 1-10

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

### 初始化
```python
from iqg import QuestionGenerator
qg = QuestionGenerator(seed=42)
```

### 生成题目
```python
knowledge_point = {
    "name": "数学-一元一次方程",
    "description": "解一元一次方程 ax+b=c 的基本方法与步骤",
    "difficulty_level": 5,
    "cognitive_level": "应用",
}
config = {
    "question_type": "选择题",
    "difficulty": "中等",
    "count": 5,
    "language": "中文",
    "format_spec": {"include_explanation": True, "options_count": 4},
}
output = qg.generate_questions(knowledge_point, config)
```
- 返回：符合上文 `GenerationOutput` 的字典

### 单题质检
```python
result = qg.validate_question(question_dict, knowledge_point)
# {"passed": True/False, "score": 0.0-1.0, "messages": [..]}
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
  --options_count 4 \
  --seed 42 \
  --save
```
- 输出到标准输出，并在 `--save` 时写入 `history/generation_*.json`

## 错误与返回码
- 参数校验失败：抛出 `ValueError`（Python）；CLI 非 0 退出码。
- 题目质量未达标：该题会被过滤，不影响整体 JSON 输出格式。

## 版本与扩展
- 新增题型：扩展 `SUPPORTED_TYPES` 并在 `RuleBasedQuestionGenerator.generate_one` 中实现。
- 替换生成引擎：实现 `BaseQuestionGenerator` 接口并在 `QuestionGenerator` 中注入。
- 质量验证增强：扩展 `QualityValidator` 规则或引入外部标准校验。