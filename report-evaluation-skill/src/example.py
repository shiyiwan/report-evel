from src.report_evaluator import ReportEvaluator
from pathlib import Path


def example_usage():
    print('=' * 60)
    print('研报评测分析系统 - 使用示例')
    print('=' * 60)
    print()

    evaluator = ReportEvaluator()

    test_dir = Path(__file__).parent.parent
    report_dir = test_dir / 'report'

    if report_dir.exists():
        pdf_files = list(report_dir.glob('*.pdf'))
        if pdf_files:
            sample_file = str(pdf_files[0])
            print(f'1. 评测文件: {Path(sample_file).name}')
            print()

            eval_result = evaluator.evaluate_file(sample_file)
            print('2. 评测提示词已生成')
            print()

            print('3. 模拟LLM返回结果 (为演示，我们使用一个简化的示例)')
            print()

            mock_llm_response = '''```json
{
  "summary": {
    "total_score": 85,
    "grade": "良好",
    "overall_assessment": "该研报整体质量良好，结构完整，内容充实，数据支撑充分，但在投资主题提炼和观点原创性方面还有提升空间。"
  },
  "dimensions": {
    "structural_integrity": {
      "score": 17,
      "max_score": 20,
      "items": {
        "title_abstract": {
          "score": 4,
          "max_score": 4,
          "assessment": "标题格式规范（机构+类型+主题），摘要准确概括核心观点和结论"
        },
        "analyst_info": {
          "score": 3,
          "max_score": 3,
          "assessment": "包含完整的分析师信息，包括姓名、执业编号、联系方式"
        },
        "table_of_contents": {
          "score": 3,
          "max_score": 3,
          "assessment": "目录层次清晰，包含图表目录，与正文对应"
        },
        "core_content": {
          "score": 5,
          "max_score": 6,
          "assessment": "内容覆盖全面，章节划分合理，衔接自然"
        },
        "risk_warning": {
          "score": 2,
          "max_score": 4,
          "assessment": "有风险提示，但不够全面具体"
        }
      }
    },
    "content_quality": {
      "score": 30,
      "max_score": 35,
      "items": {
        "investment_theme": {
          "score": 4,
          "max_score": 6,
          "assessment": "投资主题提炼较好，但可以更突出"
        },
        "originality": {
          "score": 4,
          "max_score": 6,
          "assessment": "有一定创新性，但不够突出"
        },
        "logical_rigor": {
          "score": 6,
          "max_score": 7,
          "assessment": "逻辑较严谨，论证充分"
        },
        "data_support": {
          "score": 7,
          "max_score": 7,
          "assessment": "数据充分准确，图表丰富，与观点高度契合"
        },
        "timeliness": {
          "score": 5,
          "max_score": 5,
          "assessment": "内容时效性强，使用最新数据"
        },
        "practicality": {
          "score": 4,
          "max_score": 4,
          "assessment": "实用性较强，包含标的推荐，有参考价值"
        }
      }
    },
    "expression_standardization": {
      "score": 18,
      "max_score": 20,
      "items": {
        "writing": {
          "score": 5,
          "max_score": 5,
          "assessment": "文字流畅，用词准确，表达清晰"
        },
        "chart_quality": {
          "score": 4,
          "max_score": 5,
          "assessment": "图表较清晰，标注较完整"
        },
        "format_standard": {
          "score": 5,
          "max_score": 5,
          "assessment": "格式规范统一，符合专业标准"
        },
        "length_control": {
          "score": 4,
          "max_score": 5,
          "assessment": "篇幅基本合适，详略得当"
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
          "assessment": "数据来源权威可靠，标注清晰"
        },
        "analysis_method": {
          "score": 5,
          "max_score": 6,
          "assessment": "分析方法科学合理"
        },
        "historical_prospects": {
          "score": 5,
          "max_score": 6,
          "assessment": "历史数据回溯与未来展望结合较好"
        },
        "logical_chain": {
          "score": 5,
          "max_score": 7,
          "assessment": "逻辑链条完整清晰"
        }
      }
    }
  },
  "improvement_suggestions": [
    "进一步提炼投资主题，突出核心价值和创新点",
    "增强观点的原创性和独特性",
    "完善风险提示，使其更加全面具体"
  ]
}
```'''

            processed = evaluator.process_llm_result(mock_llm_response)

            if processed['status'] == 'success':
                print('4. LLM结果解析成功')
                print()

                print('5. 格式化评测报告:')
                print('-' * 60)
                print(evaluator.format_result_as_text(processed['result']))

                output_dir = test_dir / 'evaluation_results'
                if not output_dir.exists():
                    output_dir.mkdir()

                json_output = output_dir / f'{Path(sample_file).stem}_evaluation.json'
                text_output = output_dir / f'{Path(sample_file).stem}_evaluation.txt'

                evaluator.save_result(processed['result'], str(json_output), 'json')
                evaluator.save_result(processed['result'], str(text_output), 'text')

                print()
                print(f'6. 评测结果已保存到:')
                print(f'   - {json_output}')
                print(f'   - {text_output}')
            else:
                print(f'错误: {processed["error"]}')
        else:
            print('report 目录中没有找到 PDF 文件')
    else:
        print('report 目录不存在')


if __name__ == '__main__':
    example_usage()
