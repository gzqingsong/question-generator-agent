# 智能出题智能体 (Intelligent Question Generator)

一个基于规则与校验的轻量级题目生成引擎，满足多题型、难度调节、质量评估、去重与导出等需求。

- API 文档见：docs/API.md

## 快速开始

1. 创建并激活虚拟环境（可选）
2. 安装依赖

```bash
pip install -r requirements.txt
```

3. 运行 CLI 生成样例题目

```bash
python cli.py \
  --name 数学-一元一次方程 \
  --desc "解一元一次方程的基本方法与步骤" \
  --kp_difficulty 5 \
  --cognitive 应用 \
  --qtype 选择题 \
  --difficulty 中等 \
  --count 5 \
  --language 中文
```

生成结果将输出到终端，并同步写入 `./history/generation_*.json`。

## 功能特性
- 多题型：选择题（单选/多选）、填空题、解答题、判断题、计算题
- 智能难度调整（1-10）与布鲁姆认知目标（记忆/理解/应用/分析/评价/创造）
- 批量生成（单次最多 10 题）、质量评估、去重与相似度检测
- 模板管理、历史记录、JSON 导出

## 结构
```
iqg/
  orchestrator.py      # QuestionGenerator 主编排
  rule_generator.py    # 规则引擎生成器
  generator_base.py    # 抽象生成器接口
  quality.py           # 质量验证与评分
  similarity.py        # 去重与相似度检测
  templates.py         # 题目模板
  models.py            # 数据模型与类型
  exporter.py          # JSON 导出
  history.py           # 生成历史存储
cli.py                 # 命令行入口
```

## 测试
```bash
python -m pytest -q
```

## 许可
本项目示例代码以 MIT 协议提供，用于演示参考。
