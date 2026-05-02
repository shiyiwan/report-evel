# 研报评测技能 (report-evaluation-skill)

一个用于自动评估金融研报文档质量的AI技能，支持PDF和TXT格式输入，提供多维度分析、详细评分依据和改进建议。

## 功能特点

- 📄 **智能文档解析**：支持PDF和TXT格式研报文档解析
- 📊 **四大维度评测**：从结构完整性、内容质量、表达规范性、数据与论证全面评估
- 📝 **详细评测报告**：输出完整的评分依据和针对性改进建议
- 💾 **多种格式输出**：支持JSON和文本格式保存评测结果
- 🗣️ **自然语言交互**：支持对评测结果进行追问和调整

## 快速开始

### 安装依赖

```bash
pip install pdfplumber
```

### 基本使用

```python
from src.report_evaluator import ReportEvaluator

# 初始化评测器
evaluator = ReportEvaluator()

# 评测PDF文件
result = evaluator.evaluate_file('path/to/your/report.pdf')

# 将生成的提示词发送给LLM获取JSON格式的评测结果
# 然后处理LLM返回的结果
llm_response = "从LLM获得的JSON响应..."
processed = evaluator.process_llm_result(llm_response)

if processed['status'] == 'success':
    # 格式化输出评测报告
    print(evaluator.format_result_as_text(processed['result']))
    
    # 保存评测结果
    evaluator.save_result(processed['result'], 'evaluation.json', 'json')
    evaluator.save_result(processed['result'], 'evaluation.txt', 'text')
```

### 运行示例

```bash
python src/example.py
```

## 修改评测标准

本项目采用单一数据源机制，评测标准统一存储在 `prompts/evaluation_criteria.json` 文件中。这种设计确保了标准修改后所有文档自动同步，避免了多文件维护不一致的问题。

### 单一数据源机制

- **唯一数据源**：`prompts/evaluation_criteria.json` 是评测标准的唯一来源
- **自动同步**：修改 JSON 文件后，运行同步脚本自动更新所有衍生文档
- **一致性保证**：无需手动在多个文件中维护相同内容

### 修改标准工作流程

#### 1. 修改 prompts/evaluation_criteria.json

打开 JSON 文件，根据需要调整评测维度、评分项或评分标准：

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
            {"score": 4, "description": "标题格式规范，摘要准确概括核心观点"},
            {"score": 2, "description": "标题基本准确，摘要内容较完整"},
            {"score": 0, "description": "标题模糊，摘要缺失"}
          ]
        }
      ]
    }
  ],
  "grades": [
    {"name": "优秀", "min_score": 90, "max_score": 100},
    {"name": "良好", "min_score": 80, "max_score": 89},
    {"name": "合格", "min_score": 70, "max_score": 79},
    {"name": "基本合格", "min_score": 60, "max_score": 69},
    {"name": "不合格", "min_score": 0, "max_score": 59}
  ]
}
```

#### 2. 运行同步脚本

修改完成后，在项目根目录运行同步脚本：

```bash
python src/update_docs.py
```

脚本会自动更新以下文件：

| 文件 | 说明 |
|------|------|
| `研报质量评测标准.md` | 表格形式的评测标准总览 |

#### 3. 验证更新结果

运行一致性检查：

```bash
python src/update_docs.py --check
```

正常输出示例：

```
ℹ JSON源文件: prompts/evaluation_criteria.json
ℹ 处理文件: 研报质量评测标准.md
✓ 研报质量评测标准.md: 一致
==================================================
✓ 所有文件均一致
==================================================
```

如果发现不一致，脚本会提示具体需要更新的文件。

### 修改示例

假设需要将"结构完整性"维度的总分从 20 分调整为 25 分：

1. 编辑 `prompts/evaluation_criteria.json`，找到对应维度修改 `max_score`

```json
{
  "id": "structural_integrity",
  "name": "结构完整性",
  "max_score": 25,  // 从 20 改为 25
  ...
}
```

2. 同时需要调整其他维度的分数以保持总分 100 不变，或按需修改总分

3. 运行 `python src/update_docs.py` 完成同步

## 评测维度

### 一、结构完整性（20分）
- 标题与摘要（4分）
- 目录结构（4分）
- 核心内容（6分）
- 附录与参考文献（3分）
- 风险提示（3分）

### 二、内容质量（35分）
- 观点原创性（7分）
- 逻辑严谨性（8分）
- 数据支撑（8分）
- 时效性（6分）
- 实用性（6分）

### 三、表达规范性（20分）
- 文字表达（6分）
- 图表质量（5分）
- 格式规范（5分）
- 篇幅控制（4分）

### 四、数据与论证（25分）
- 数据来源（6分）
- 分析方法（7分）
- 案例展示（6分）
- 逻辑链条（6分）

## 评分等级

| 总分区间 | 等级 | 评价说明 |
|---------|------|---------|
| 90-100分 | 优秀 | 质量卓越，具有重要参考价值 |
| 80-89分 | 良好 | 质量较高，具有较好参考价值 |
| 70-79分 | 合格 | 质量达标，具有一定参考价值 |
| 60-69分 | 基本合格 | 存在一定不足，但仍有参考意义 |
| 60分以下 | 不合格 | 质量较差，参考价值有限 |

## 项目结构

```
report-evaluation-skill/
├── SKILL.md                     # Skills规范元数据文件
├── README.md                    # 项目说明文档
├── 研报质量评测标准.md           # 自动生成的表格形式标准
├── requirements.txt             # 依赖文件
├── src/                         # 源代码目录
│   ├── __init__.py
│   ├── example.py                # 使用示例脚本
│   ├── document_parser.py       # 文档解析模块
│   ├── report_evaluator.py      # 评测核心模块
│   └── update_docs.py           # 文档同步脚本（单一数据源同步）
├── prompts/                     # 提示词模板目录
│   └── evaluation_criteria.json # ★ 唯一数据源：评测标准定义
├── report/                      # 研报示例目录
├── extracted_texts/             # 提取的文本目录
└── evaluation_results/          # 评测结果目录
```

> **单一数据源说明**：`prompts/evaluation_criteria.json` 是评测标准的唯一数据源。修改该文件后，运行 `python src/update_docs.py` 自动同步所有衍生文档。

## API文档

### ReportEvaluator 类

#### 初始化

```python
evaluator = ReportEvaluator(prompts_dir=None)
```

#### 主要方法

##### evaluate_file(file_path)
评测本地研报文件（PDF或TXT）。

**参数：**
- `file_path` (str): 研报文件路径

**返回：**
- `dict`: 包含评测提示词等信息

##### evaluate_text(text_content)
直接评测文本内容。

**参数：**
- `text_content` (str): 研报文本内容

**返回：**
- `dict`: 包含评测提示词等信息

##### process_llm_result(llm_response)
处理从LLM返回的评测结果。

**参数：**
- `llm_response` (str): LLM返回的JSON响应

**返回：**
- `dict`: 处理后的结果，包含状态和数据

##### format_result_as_text(result)
将评测结果格式化为易读的文本格式。

**参数：**
- `result` (dict): 评测结果数据

**返回：**
- `str`: 格式化后的文本报告

##### save_result(result, output_path, format='json')
保存评测结果到文件。

**参数：**
- `result` (dict): 评测结果数据
- `output_path` (str): 输出文件路径
- `format` (str): 输出格式，'json'或'text'

### DocumentParser 类

#### 主要方法

##### parse_pdf(file_path)
解析PDF文档。

##### parse_txt(file_path)
解析TXT文档。

##### parse_document(file_path)
根据文件扩展名自动选择解析方式。

##### parse_directory(directory_path)
批量解析目录中的文档。

## 使用示例

### 示例1：基础评测流程

```python
from src.report_evaluator import ReportEvaluator

# 初始化
evaluator = ReportEvaluator()

# 评测文件
result = evaluator.evaluate_file('research_report.pdf')

# 将提示词发送给LLM获取评测结果
# 这里模拟LLM返回结果
mock_llm_result = '''```json
{
  "summary": {
    "total_score": 82,
    "grade": "良好",
    "overall_assessment": "这份研报整体质量良好，结构完整，数据详实，但在原创性方面还有提升空间。"
  },
  "dimensions": {
    "structural_integrity": {
      "score": 18,
      "max_score": 20,
      "items": {
        "title_abstract": {
          "score": 4,
          "max_score": 4,
          "assessment": "标题准确概括研究主题，摘要内容完整，包含研究目的、方法和主要结论"
        },
        "table_of_contents": {
          "score": 4,
          "max_score": 4,
          "assessment": "目录层次清晰，逻辑连贯，章节划分合理"
        },
        "core_content": {
          "score": 5,
          "max_score": 6,
          "assessment": "内容完整覆盖研究主题，章节衔接自然"
        },
        "appendix_references": {
          "score": 2,
          "max_score": 3,
          "assessment": "有参考文献，但标注格式可以更规范"
        },
        "risk_warning": {
          "score": 3,
          "max_score": 3,
          "assessment": "风险提示具体全面，有针对性"
        }
      }
    },
    "content_quality": {
      "score": 27,
      "max_score": 35,
      "items": {
        "originality": {
          "score": 4,
          "max_score": 7,
          "assessment": "观点较为常规，创新性一般"
        },
        "logical_rigor": {
          "score": 7,
          "max_score": 8,
          "assessment": "逻辑严谨，论证充分"
        },
        "data_support": {
          "score": 7,
          "max_score": 8,
          "assessment": "数据详实，支撑有力"
        },
        "timeliness": {
          "score": 5,
          "max_score": 6,
          "assessment": "数据较新，时效性良好"
        },
        "practicality": {
          "score": 4,
          "max_score": 6,
          "assessment": "实用性较好，有一定参考价值"
        }
      }
    },
    "expression_standardization": {
      "score": 17,
      "max_score": 20,
      "items": {
        "writing": {
          "score": 5,
          "max_score": 6,
          "assessment": "文字流畅，表达清晰"
        },
        "chart_quality": {
          "score": 4,
          "max_score": 5,
          "assessment": "图表清晰，与文字内容对应"
        },
        "format_standard": {
          "score": 4,
          "max_score": 5,
          "assessment": "格式规范"
        },
        "length_control": {
          "score": 4,
          "max_score": 4,
          "assessment": "篇幅适中，详略得当"
        }
      }
    },
    "data_argumentation": {
      "score": 20,
      "max_score": 25,
      "items": {
        "data_source": {
          "score": 5,
          "max_score": 6,
          "assessment": "数据来源权威，标注规范"
        },
        "analysis_method": {
          "score": 5,
          "max_score": 7,
          "assessment": "分析方法科学合理"
        },
        "case_presentation": {
          "score": 5,
          "max_score": 6,
          "assessment": "案例典型具体"
        },
        "logical_chain": {
          "score": 5,
          "max_score": 6,
          "assessment": "逻辑链条完整清晰"
        }
      }
    }
  },
  "improvement_suggestions": [
    "增加研究观点的原创性，提出更独特的见解",
    "完善参考文献的标注格式",
    "进一步优化分析方法的严谨性"
  ]
}
```'''

# 处理结果
processed = evaluator.process_llm_result(mock_llm_result)

if processed['status'] == 'success':
    # 输出报告
    print(evaluator.format_result_as_text(processed['result']))
    
    # 保存结果
    evaluator.save_result(processed['result'], 'result.json', 'json')
    evaluator.save_result(processed['result'], 'result.txt', 'text')
```

### 示例2：批量处理

```python
from src.report_evaluator import ReportEvaluator
from pathlib import Path

evaluator = ReportEvaluator()

# 批量处理目录中的研报
report_dir = Path('path/to/reports')
output_dir = Path('path/to/results')
output_dir.mkdir(exist_ok=True)

for report_file in report_dir.glob('*.pdf'):
    print(f'评测: {report_file.name}')
    
    # 评测文件
    eval_result = evaluator.evaluate_file(str(report_file))
    
    # 这里应该将提示词发送给LLM并获取结果
    # 处理LLM结果并保存
    # processed = evaluator.process_llm_result(llm_result)
    # evaluator.save_result(processed['result'], 
    #                     str(output_dir / f'{report_file.stem}_result.json'))
```

### 示例3：仅使用文档解析器

```python
from src.document_parser import DocumentParser

parser = DocumentParser()

# 解析PDF
pdf_result = parser.parse_pdf('report.pdf')
print(f'页数: {pdf_result["page_count"]}')
print(f'完整文本长度: {len(pdf_result["full_text"])}')

# 保存提取的文本
parser.save_text_to_file(pdf_result['full_text'], 'extracted.txt')

# 批量解析
results = parser.parse_directory('reports/')
for result in results:
    print(f'{result["file_path"]}: {result["page_count"]}页')
```

## 注意事项

1. **PDF文件要求**：确保PDF文件格式正确且内容可解析，扫描件PDF需要先进行OCR处理
2. **LLM响应格式**：LLM返回的结果需要符合预期的JSON格式
3. **评测结果参考性**：评测结果仅供参考，最终判断还需要专业人士审核
4. **性能考虑**：对于大型PDF文件，解析和评测可能需要较长时间
5. **依赖安装**：确保安装了所有必要的依赖库

## 配置说明

### 评测标准配置（单一数据源）

评测标准统一存储在 `prompts/evaluation_criteria.json` 文件中，这是唯一数据源。

修改该文件后，运行同步脚本自动更新所有衍生文档：

```bash
python src/update_docs.py
```

脚本支持以下参数：

| 参数 | 说明 |
|------|------|
| 无参数 | 运行同步更新 |
| `--check` | 检查一致性，不更新 |
| `--force` | 强制重新生成所有文件 |
| `--json-path <路径>` | 指定 JSON 文件路径 |

## 常见问题

**Q: 如何修改评测标准？**
A: 评测标准存储在 `prompts/evaluation_criteria.json` 文件中，这是唯一数据源。修改该文件后，运行 `python src/update_docs.py` 自动同步更新 `研报质量评测标准.md` 文档。

**Q: 修改评测标准后需要做什么？**
A: 修改 `prompts/evaluation_criteria.json` 后，运行 `python src/update_docs.py` 即可自动同步 `研报质量评测标准.md` 文档。可选使用 `python src/update_docs.py --check` 验证一致性。

**Q: 支持哪些文档格式？**
A: 目前支持PDF和TXT格式。

**Q: 如何处理扫描版PDF？**
A: 扫描版PDF需要先使用OCR工具转换为文本格式。

**Q: 评测时间需要多久？**
A: 取决于文档大小和LLM响应速度，通常在2分钟以内。

**Q: 可以批量评测吗？**
A: 可以，通过编程方式批量调用评测接口即可。

## 版本历史

### v1.0.0 (2026-05-02)
- 初始版本发布
- 支持PDF和TXT格式文档解析
- 实现四大维度的评测框架
- 提供完整的评测报告输出
- 支持JSON和文本格式结果保存

## 许可证

本项目仅供学习和研究使用。

## 贡献

欢迎提交Issue和Pull Request来改进这个项目！

## 联系方式

如有问题或建议，请通过Issue反馈。
