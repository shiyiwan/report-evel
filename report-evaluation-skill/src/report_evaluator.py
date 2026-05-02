import os
import json
import warnings
from pathlib import Path
from typing import Dict, Union, Optional
from .document_parser import DocumentParser
from .criteria_generator import load_criteria_json


SUPPORTED_VERSION = "1.0"


class ReportEvaluator:
    """研报质量评测器

    从JSON配置动态加载评测标准，对研报进行多维度质量评估。

    评测标准通过 load_criteria_json() 从 prompts/evaluation_criteria.json 加载，
    支持版本检查以确保兼容性。

    Attributes:
        criteria: 加载的评测标准数据字典
        document_parser: 文档解析器实例
        criteria_version: 评测标准版本号
    """

    def __init__(self, criteria_path: Optional[str] = None):
        """初始化评测器

        Args:
            criteria_path: 可选的JSON评测标准文件路径，默认为 prompts/evaluation_criteria.json
        """
        self.document_parser = DocumentParser()
        self.criteria = None
        self.criteria_version = None
        self._evaluation_prompt_template = None

        self._load_criteria(criteria_path)

    def _load_criteria(self, criteria_path: Optional[str] = None) -> None:
        """从JSON文件加载评测标准

        Args:
            criteria_path: 可选的JSON文件路径

        Raises:
            FileNotFoundError: JSON文件不存在
            json.JSONDecodeError: JSON格式错误
            ValueError: 评测标准格式无效或版本不兼容
        """
        try:
            criteria_data = load_criteria_json(criteria_path)
        except FileNotFoundError as e:
            raise FileNotFoundError(
                f"评测标准文件未找到，请确保 prompts/evaluation_criteria.json 存在: {e}"
            ) from e
        except json.JSONDecodeError as e:
            raise ValueError(f"评测标准JSON格式错误: {e}") from e

        if not isinstance(criteria_data, dict):
            raise ValueError("评测标准格式无效，期望一个字典对象")

        self.criteria_version = criteria_data.get("version")
        if self.criteria_version is None:
            warnings.warn("评测标准缺少version字段，无法进行版本检查")

        if self.criteria_version and self.criteria_version != SUPPORTED_VERSION:
            raise ValueError(
                f"评测标准版本不兼容，当前支持版本: {SUPPORTED_VERSION}，"
                f"加载的版本: {self.criteria_version}"
            )

        required_fields = ["dimensions", "grades", "output_format"]
        for field in required_fields:
            if field not in criteria_data:
                raise ValueError(f"评测标准缺少必需字段: {field}")

        self.criteria = criteria_data
        self._evaluation_prompt_template = self._build_prompt_template()

    def _build_prompt_template(self) -> str:
        """从评测标准数据动态构建提示词模板

        Returns:
            生成的Markdown格式提示词模板字符串
        """
        dimensions = self.criteria.get("dimensions", [])
        grades = self.criteria.get("grades", [])
        output_format = self.criteria.get("output_format", {})

        lines = []
        lines.append("# 研报质量评测系统提示词\n")
        lines.append("你是一位专业的金融研报质量评测专家，请根据以下评测标准对给定的研报进行全面、客观、公正的质量评估。")
        lines.append("\n---\n")
        lines.append("## 评测任务说明\n")
        lines.append("请对以下研报文档进行质量评测，评测结果需要包含：")
        lines.append("1. 各维度评分及总分")
        lines.append("2. 详细的评测依据")
        lines.append("3. 针对性的改进建议")
        lines.append("\n---\n")
        lines.append("## 评测标准\n")

        lines.append("### 评分等级")
        for grade in grades:
            lines.append(f"- {grade['name']}：{grade['min_score']}-{grade['max_score']}分")
        lines.append("")

        for dim in dimensions:
            dim_name = dim.get("name", "")
            dim_max = dim.get("max_score", 0)
            items = dim.get("items", [])

            lines.append(f"### {dim_name}（{dim_max}分）")

            for item in items:
                item_name = item.get("name", "")
                item_max = item.get("max_score", 0)
                criteria_list = item.get("criteria", [])

                lines.append(f"#### {item_name}（{item_max}分）")
                for crit in criteria_list:
                    score = crit.get("score", 0)
                    desc = crit.get("description", "")
                    lines.append(f"- {score}分：{desc}")
                lines.append("")

        lines.append("---\n")
        lines.append("## 输出格式要求\n")
        lines.append("请按照以下JSON格式输出评测结果：\n")
        lines.append("```json")
        lines.append("{")
        lines.append('  "summary": {')
        lines.append('    "total_score": 0,')
        lines.append('    "grade": "优秀/良好/合格/基本合格/不合格",')
        lines.append('    "overall_assessment": "总体评价"')
        lines.append("  },")
        lines.append('  "dimensions": {')

        for i, dim in enumerate(dimensions):
            dim_id = dim.get("id", "")
            dim_name = dim.get("name", "")
            dim_max = dim.get("max_score", 0)
            items = dim.get("items", [])

            comma = "," if i < len(dimensions) - 1 else ""
            lines.append(f'    "{dim_id}": {{')
            lines.append(f'      "score": 0,')
            lines.append(f'      "max_score": {dim_max},')
            lines.append('      "items": {')
            for j, item in enumerate(items):
                item_id = item.get("id", "")
                item_max = item.get("max_score", 0)
                item_comma = "," if j < len(items) - 1 else ""
                lines.append(f'        "{item_id}": {{')
                lines.append(f'          "score": 0,')
                lines.append(f'          "max_score": {item_max},')
                lines.append('          "assessment": "评测依据"')
                lines.append(f'        }}{item_comma}')
            lines.append("      }")
            lines.append(f"    }}{comma}")
        lines.append("  },")
        lines.append('  "improvement_suggestions": [')
        lines.append('    "改进建议1",')
        lines.append('    "改进建议2",')
        lines.append('    "改进建议3"')
        lines.append("  ]")
        lines.append("}")
        lines.append("```\n")

        lines.append("---\n")
        lines.append("## 评测要求\n")
        lines.append("1. 请严格按照上述评分标准进行评测，确保评分客观公正")
        lines.append("2. 每个评分项都需要给出具体的评测依据，不能只有分数")
        lines.append("3. 改进建议需要具有针对性和可操作性")
        lines.append("4. 总体评价需要概括研报的主要优缺点")
        lines.append("5. 请确保输出格式符合要求的JSON格式")
        lines.append("\n---\n")
        lines.append("## 待评测研报内容\n")
        lines.append("{report_content}")

        return "\n".join(lines)

    def build_evaluation_prompt(self, report_content: str) -> str:
        """构建包含研报内容的完整评测提示词

        Args:
            report_content: 待评测的研报文本内容

        Returns:
            替换占位符后的完整提示词字符串

        Raises:
            ValueError: 评测标准未正确加载
        """
        if self._evaluation_prompt_template is None:
            raise ValueError(
                "评测提示词模板未初始化，请确保评测标准已正确加载"
            )

        return self._evaluation_prompt_template.replace("{report_content}", report_content)
    
    def parse_document(self, file_path: str) -> Dict[str, Union[str, list]]:
        return self.document_parser.parse_document(file_path)
    
    def evaluate_file(self, file_path: str) -> Dict:
        doc_data = self.parse_document(file_path)
        prompt = self.build_evaluation_prompt(doc_data['full_text'])
        
        evaluation_result = {
            'file_path': file_path,
            'evaluation_prompt': prompt,
            'status': 'ready_for_llm',
            'note': '请将此提示词发送给LLM获取评测结果，然后使用 process_llm_result() 处理返回的JSON'
        }
        
        return evaluation_result
    
    def evaluate_text(self, text_content: str) -> Dict:
        prompt = self.build_evaluation_prompt(text_content)
        
        evaluation_result = {
            'text_preview': text_content[:500] + '...' if len(text_content) > 500 else text_content,
            'evaluation_prompt': prompt,
            'status': 'ready_for_llm',
            'note': '请将此提示词发送给LLM获取评测结果，然后使用 process_llm_result() 处理返回的JSON'
        }
        
        return evaluation_result
    
    def process_llm_result(self, llm_response: str) -> Dict:
        try:
            json_start = llm_response.find('```json')
            json_end = llm_response.rfind('```')
            
            if json_start != -1 and json_end != -1:
                json_str = llm_response[json_start + 7:json_end].strip()
            else:
                json_str = llm_response.strip()
            
            result = json.loads(json_str)
            return {
                'status': 'success',
                'result': result
            }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'raw_response': llm_response
            }
    
    def format_result_as_text(self, result: Dict) -> str:
        lines = []
        
        summary = result.get('summary', {})
        lines.append('=' * 60)
        lines.append('研报质量评测报告')
        lines.append('=' * 60)
        lines.append(f'总分: {summary.get("total_score", 0)} / 100')
        lines.append(f'等级: {summary.get("grade", "未评级")}')
        lines.append(f'总体评价: {summary.get("overall_assessment", "")}')
        lines.append('')
        
        dimensions = result.get('dimensions', {})
        
        dimension_names = {
            'structural_integrity': '一、结构完整性',
            'content_quality': '二、内容质量',
            'expression_standardization': '三、表达规范性',
            'data_argumentation': '四、数据与论证'
        }
        
        for dim_key, dim_name in dimension_names.items():
            dim_data = dimensions.get(dim_key, {})
            lines.append(dim_name)
            lines.append(f'  得分: {dim_data.get("score", 0)} / {dim_data.get("max_score", 0)}')
            lines.append('  分项评测:')
            
            items = dim_data.get('items', {})
            item_display_names = {
                'title_abstract': '标题与摘要',
                'table_of_contents': '目录结构',
                'core_content': '核心内容',
                'appendix_references': '附录与参考文献',
                'risk_warning': '风险提示',
                'originality': '观点原创性',
                'logical_rigor': '逻辑严谨性',
                'data_support': '数据支撑',
                'timeliness': '时效性',
                'practicality': '实用性',
                'writing': '文字表达',
                'chart_quality': '图表质量',
                'format_standard': '格式规范',
                'length_control': '篇幅控制',
                'data_source': '数据来源',
                'analysis_method': '分析方法',
                'case_presentation': '案例展示',
                'logical_chain': '逻辑链条'
            }
            
            for item_key, item_data in items.items():
                display_name = item_display_names.get(item_key, item_key)
                lines.append(f'    - {display_name}: {item_data.get("score", 0)} / {item_data.get("max_score", 0)}')
                lines.append(f'      {item_data.get("assessment", "")}')
            lines.append('')
        
        suggestions = result.get('improvement_suggestions', [])
        if suggestions:
            lines.append('改进建议:')
            for i, suggestion in enumerate(suggestions, 1):
                lines.append(f'  {i}. {suggestion}')
        
        lines.append('=' * 60)
        
        return '\n'.join(lines)
    
    def save_result(self, result: Dict, output_path: str, format: str = 'json'):
        if format == 'json':
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
        elif format == 'text':
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(self.format_result_as_text(result))


def main():
    evaluator = ReportEvaluator()
    
    print('=== 研报评测分析系统 ===\n')
    
    test_dir = Path(__file__).parent.parent.parent
    report_dir = test_dir / 'report'
    
    if report_dir.exists():
        pdf_files = list(report_dir.glob('*.pdf'))
        if pdf_files:
            sample_file = str(pdf_files[0])
            print(f'使用示例文件进行测试: {Path(sample_file).name}\n')
            
            result = evaluator.evaluate_file(sample_file)
            print('评测提示词已生成，可以发送给LLM获取评测结果。')
            print(f'\n提示词预览 (前500字):')
            print('-' * 60)
            print(result['evaluation_prompt'][:500] + '...')
            print('-' * 60)
            
            print('\n提示: 获取LLM的JSON响应后，可以使用 process_llm_result() 处理结果')
        else:
            print('report 目录中没有找到 PDF 文件')
    else:
        print('report 目录不存在')


if __name__ == "__main__":
    main()
