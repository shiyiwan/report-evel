---
name: report-evaluation-skill
description: 研报质量评测技能，用于自动评估研报文档的质量，包含多维度评分、评测依据和改进建议
---

# report-evaluation-skill

## 功能描述

本技能用于自动评估金融研报文档的质量，支持 PDF 和 TXT 格式输入。基于《研报质量评测标准》，从结构完整性、内容质量、表达规范性、数据与论证四个维度进行多维度分析，并输出详细的评测报告和改进建议。

## 单一数据源

评测标准采用单一数据源设计，所有评测依据均存储在 `prompts/evaluation_criteria.json` 文件中。这种设计确保了标准的一致性维护，避免了多文件同步不一致的问题。

### 核心优势

- **一处修改，处处生效**：只需修改 `evaluation_criteria.json`，其他文档会自动同步
- **避免不一致**：无需在多个文件中维护相同内容，消除版本不同步的风险
- **结构化存储**：JSON 格式便于程序读取和版本控制

### 同步机制

修改 `evaluation_criteria.json` 后，运行以下命令自动更新所有衍生文档：

```bash
python src/update_docs.py
```

单一数据源更新后，运行以下命令自动同步衍生文档：

### 修改标准工作流程

1. 修改 `prompts/evaluation_criteria.json` 文件
2. 运行 `python src/update_docs.py` 更新文档
3. 使用 `python src/update_docs.py --check` 验证一致性

## 功能列表

- 📄 **文档解析**：支持 PDF 和 TXT 格式研报文档解析
- 📊 **多维度评测**：从四个维度对研报进行全面质量评估
  - 结构完整性（20分）
  - 内容质量（35分）
  - 表达规范性（20分）
  - 数据与论证（25分）
- 📝 **详细报告**：输出详细的评测依据和改进建议
- 💾 **结果保存**：支持 JSON 和文本格式保存评测结果
- 🗣️ **交互对话**：支持对评测结果进行追问和调整

## 使用说明

### 快速开始

```python
from src.report_evaluator import ReportEvaluator

# 初始化评测器
evaluator = ReportEvaluator()

# 评测文件
result = evaluator.evaluate_file('path/to/report.pdf')

# 将提示词发送给LLM获取JSON响应后，处理结果
processed = evaluator.process_llm_result(llm_response_str)

# 格式化输出
if processed['status'] == 'success':
    print(evaluator.format_result_as_text(processed['result']))

    # 保存结果
    evaluator.save_result(processed['result'], 'result.json', 'json')
```

### 修改评测标准

当需要调整评测维度、评分标准或评分等级时，只需修改单一数据源文件。

#### 修改 evaluation_criteria.json

打开 `prompts/evaluation_criteria.json`，根据需要调整以下内容：

```json
{
  "version": "1.0",
  "dimensions": [
    {
      "id": "structural_integrity",
      "name": "结构完整性",
      "max_score": 20,
      "items": [
        {
          "id": "title_abstract",
          "name": "标题与摘要",
          "max_score": 4,
          "criteria": [
            {"score": 4, "description": "优秀标准描述"},
            {"score": 2, "description": "中等标准描述"},
            {"score": 0, "description": "较差标准描述"}
          ]
        }
      ]
    }
  ],
  "grades": [
    {"name": "优秀", "min_score": 90, "max_score": 100},
    {"name": "良好", "min_score": 80, "max_score": 89}
  ]
}
```

#### 运行同步脚本

修改完成后，运行同步脚本自动更新所有文档：

```bash
python src/update_docs.py
```

#### 检查一致性

可以使用 `--check` 参数检查现有文件是否与 JSON 源一致：

```bash
python src/update_docs.py --check
```

如果所有文件一致，输出：

```
ℹ 处理文件: 研报质量评测标准.md
✓ 研报质量评测标准.md: 一致
==================================================
✓ 所有文件均一致
==================================================
```

如果发现不一致，会提示具体是哪个文件需要更新。

### 评测维度说明

#### 一、结构完整性（20分）
- 标题与摘要（4分）
- 目录结构（4分）
- 核心内容（6分）
- 附录与参考文献（3分）
- 风险提示（3分）

#### 二、内容质量（35分）
- 观点原创性（7分）
- 逻辑严谨性（8分）
- 数据支撑（8分）
- 时效性（6分）
- 实用性（6分）

#### 三、表达规范性（20分）
- 文字表达（6分）
- 图表质量（5分）
- 格式规范（5分）
- 篇幅控制（4分）

#### 四、数据与论证（25分）
- 数据来源（6分）
- 分析方法（7分）
- 案例展示（6分）
- 逻辑链条（6分）

### 评分等级

- **优秀**：90-100分 - 质量卓越，具有重要参考价值
- **良好**：80-89分 - 质量较高，具有较好参考价值
- **合格**：70-79分 - 质量达标，具有一定参考价值
- **基本合格**：60-69分 - 存在一定不足，但仍有参考意义
- **不合格**：60分以下 - 质量较差，参考价值有限

## 示例

### 示例1：评测本地研报文件

```python
from src.report_evaluator import ReportEvaluator

evaluator = ReportEvaluator()

# 评测PDF文件
result = evaluator.evaluate_file('example_research_report.pdf')

# 生成的评测提示词可以发送给LLM
print(result['evaluation_prompt'])
```

### 示例2：处理LLM返回的结果

```python
# 假设从LLM获得了JSON格式的评测结果
llm_response = '''```json
{
  "summary": {
    "total_score": 85,
    "grade": "良好",
    "overall_assessment": "研报整体质量良好..."
  },
  "dimensions": {...},
  "improvement_suggestions": [...]
}
```'''

# 处理结果
processed = evaluator.process_llm_result(llm_response)

if processed['status'] == 'success':
    # 格式化输出
    print(evaluator.format_result_as_text(processed['result']))
    
    # 保存结果
    evaluator.save_result(processed['result'], 'evaluation_result.json', 'json')
```

### 示例3：评测纯文本内容

```python
# 直接评测文本内容
text_content = """这里是研报的文本内容..."""
result = evaluator.evaluate_text(text_content)
```

## 目录结构

```
report-evaluation-skill/
├── SKILL.md                    # 技能元数据文件
├── README.md                   # 项目说明文档
├── src/
│   ├── example.py               # 使用示例
├── 研报质量评测标准.md          # 自动生成的表格形式标准
├── src/                        # 源代码目录
│   ├── document_parser.py      # 文档解析模块
│   ├── report_evaluator.py     # 评测核心模块
│   └── update_docs.py          # 文档同步脚本
├── prompts/                    # 提示词模板目录
│   └── evaluation_criteria.json # ★ 单一数据源：评测标准定义
├── report/                     # 测试研报目录（可选）
├── extracted_texts/           # 提取的文本目录（可选）
└── evaluation_results/         # 评测结果目录（可选）
```

> **重要提示**：`prompts/evaluation_criteria.json` 是评测标准的唯一数据源，修改后运行 `python src/update_docs.py` 自动同步其他文档。

## 依赖安装

```bash
pip install pdfplumber
```

## 渐进式披露

### 初始阶段
- 基本功能介绍和快速开始示例
- 评测维度和评分标准说明

### 进阶阶段
- 详细的API文档和参数说明
- 批量处理和结果分析方法
- 自定义评测标准的配置方法

### 专家阶段
- 高级使用技巧和优化方案
- 集成到更大的应用系统的指导
- 性能调优和最佳实践

## 注意事项

- 确保PDF文件格式正确且可解析
- LLM返回的结果需要符合预期的JSON格式
- 评测结果仅供参考，最终判断还需要专业人士审核
- 对于扫描件PDF（纯图片），可能需要先进行OCR处理

## 更新日志

### v1.0.0
- 初始版本发布
- 支持PDF和TXT格式文档解析
- 实现四大维度的评测框架
- 提供完整的评测报告输出
