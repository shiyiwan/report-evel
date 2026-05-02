#!/usr/bin/env python3
"""
研报质量评测标准文档同步更新脚本

功能说明：
    本脚本从 evaluation_criteria.json 源文件自动生成所有衍生文档，包括：
    - 研报质量评测标准.md（项目根目录表格形式标准）

使用方法：
    python scripts/update_docs.py                    # 运行更新
    python scripts/update_docs.py --check            # 检查一致性（不更新）
    python scripts/update_docs.py --force             # 强制重新生成
    python scripts/update_docs.py --json-path <路径>  # 指定JSON文件路径
    python scripts/update_docs.py --help              # 显示帮助信息

参数说明：
    --check       检测现有文件是否与JSON源一致，不执行更新
    --force       强制重新生成所有文件，即使没有变化
    --json-path   指定JSON文件路径（可选，默认为 prompts/evaluation_criteria.json）
"""

import argparse
import json
import os
import sys
from pathlib import Path


class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'


def print_success(msg):
    print(f"{Colors.GREEN}✓ {msg}{Colors.RESET}")


def print_error(msg):
    print(f"{Colors.RED}✗ {msg}{Colors.RESET}")


def print_warning(msg):
    print(f"{Colors.YELLOW}⚠ {msg}{Colors.RESET}")


def print_info(msg):
    print(f"{Colors.BLUE}ℹ {msg}{Colors.RESET}")


def load_json(json_path):
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print_error(f"JSON文件不存在: {json_path}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print_error(f"JSON解析失败: {e}")
        sys.exit(1)
    except PermissionError:
        print_error(f"无权限读取文件: {json_path}")
        sys.exit(1)


def generate_criteriaMd(data):
    lines = ["# 研报质量评测标准", "", "## 评分等级说明"]
    grades = data.get("grades", [])
    for g in grades:
        lines.append(f"- {g['name']}：{g['min_score']}-{g['max_score']}分")
    lines.append("")
    lines.append("---")

    for dim in data.get("dimensions", []):
        lines.append(f"## {dim['name']}（{dim['max_score']}分）")
        for idx, item in enumerate(dim.get("items", []), 1):
            lines.append(f"### {idx}.{item['name']}（{item['max_score']}分）")
            for criteria in item.get("criteria", []):
                lines.append(f"- **{criteria['score']}分**：{criteria['description']}")
            lines.append("")
        lines.append("---")
    lines.append("## 总分计算")
    total = sum(d['max_score'] for d in data.get('dimensions', []))
    dim_names = " + ".join([d['name'] for d in data.get('dimensions', [])])
    lines.append(f"总分 = {dim_names}")
    return "\n".join(lines)


def generateEvaluationPromptMd(data):
    lines = [
        "# 研报质量评测系统提示词",
        "",
        "你是一位专业的金融研报质量评测专家，请根据以下评测标准对给定的研报进行全面、客观、公正的质量评估。",
        "",
        "---",
        "",
        "## 评测任务说明",
        "",
        "请对以下研报文档进行质量评测，评测结果需要包含：",
        "1. 各维度评分及总分",
        "2. 详细的评测依据",
        "3. 针对性的改进建议",
        "",
        "---",
        "",
        "## 评测标准",
        "",
        "### 评分等级"
    ]

    for g in data.get("grades", []):
        lines.append(f"- {g['name']}：{g['min_score']}-{g['max_score']}分")

    for dim in data.get("dimensions", []):
        lines.append(f"### {dim['name']}（{dim['max_score']}分）")
        for item in dim.get("items", []):
            lines.append(f"#### {item['name']}（{item['max_score']}分）")
            for criteria in item.get("criteria", []):
                lines.append(f"- {criteria['score']}分：{criteria['description']}")
        lines.append("")

    lines.extend([
        "---",
        "",
        "## 输出格式要求",
        "",
        "请按照以下JSON格式输出评测结果：",
        "",
        "```json",
        "{",
        '  "summary": {',
        '    "total_score": 0,',
        '    "grade": "优秀/良好/合格/基本合格/不合格",',
        '    "overall_assessment": "总体评价"',
        "  },"
    ])

    output_format = data.get("output_format", {})
    lines.extend([
        '  "dimensions": {'
    ])

    dims = data.get("dimensions", [])
    for i, dim in enumerate(dims):
        comma = "," if i < len(dims) - 1 else ""
        lines.append(f'    "{dim["id"]}": {{')
        lines.append(f'      "score": 0,')
        lines.append(f'      "max_score": {dim["max_score"]},')
        lines.append('      "items": {')
        items = dim.get("items", [])
        for j, item in enumerate(items):
            item_comma = "," if j < len(items) - 1 else ""
            lines.append(f'        "{item["id"]}": {{')
            lines.append(f'          "score": 0,')
            lines.append(f'          "max_score": {item["max_score"]},')
            lines.append(f'          "assessment": "评测依据"{item_comma}')
            lines.append(f'        }}{item_comma}')
        lines.append('      }')
        lines.append(f'    }}{comma}')
        lines.append('  },' if i < len(dims) - 1 else '  }')

    lines.extend([
        '  "improvement_suggestions": [',
        '    "改进建议1",',
        '    "改进建议2",',
        '    "改进建议3"',
        "  ]",
        "}",
        "```",
        "",
        "---",
        "",
        "## 评测要求",
        "",
        "1. 请严格按照上述评分标准进行评测，确保评分客观公正",
        "2. 每个评分项都需要给出具体的评测依据，不能只有分数",
        "3. 改进建议需要具有针对性和可操作性",
        "4. 总体评价需要概括研报的主要优缺点",
        "5. 请确保输出格式符合要求的JSON格式",
        "",
        "---",
        "",
        "## 待评测研报内容",
        "",
        "{report_content}"
    ])

    return "\n".join(lines)


def generateRootCriteriaMd(data):
    lines = [
        "# 研报质量评测标准",
        "",
        "## 一、概述",
        "",
        "本评测标准基于对多份实际研报样例的分析，构建了一套全面、客观、可操作的研报质量评价体系，适用于各类金融研究报告、行业分析报告、宏观分析报告等。",
        "",
        "## 二、评测维度"
    ]

    for dim in data.get("dimensions", []):
        lines.append("")
        eng_name = dim["id"].replace("_", ".").title()
        lines.append(f"### {eng_name}. {dim['name']}（{dim['max_score']}分）")
        lines.append("")
        lines.append("| 评分项 | 评分标准 | 分值 |")
        lines.append("|--------|----------|------|")
        for item in dim.get("items", []):
            worst_desc = ""
            for criteria in item.get("criteria", []):
                if criteria["score"] == 0:
                    worst_desc = criteria["description"]
                    break
            if not worst_desc and item.get("criteria"):
                worst_desc = item["criteria"][-1]["description"]
            lines.append(f"| {item['name']} | {worst_desc} | {item['max_score']}分 |")

    lines.extend([
        "",
        "## 三、评分等级",
        "",
        "| 总分区间 | 等级 | 评价 |",
        "|----------|------|------|"
    ])

    for g in data.get("grades", []):
        desc_map = {
            "优秀": "质量卓越，具有重要参考价值",
            "良好": "质量较高，具有较好参考价值",
            "合格": "质量达标，具有一定参考价值",
            "基本合格": "存在一定不足，但仍有参考意义",
            "不合格": "质量较差，参考价值有限"
        }
        lines.append(f"| {g['min_score']}-{g['max_score']}分 | {g['name']} | {desc_map.get(g['name'], '')} |")

    lines.extend([
        "",
        "## 四、备注",
        "",
        "本评测标准可根据不同类型研报的特点进行适当调整，重点关注研报的核心价值，即是否能为读者提供有价值的洞察和决策支持。"
    ])

    return "\n".join(lines)


def write_file(file_path, content):
    try:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    except PermissionError:
        print_error(f"无权限写入文件: {file_path}")
        return False
    except OSError as e:
        print_error(f"写入文件失败: {e}")
        return False


def check_consistency(file_path, expected_content):
    try:
        if not os.path.exists(file_path):
            return False, "文件不存在"
        with open(file_path, 'r', encoding='utf-8') as f:
            existing = f.read()
        if existing == expected_content:
            return True, "一致"
        return False, "内容不一致"
    except Exception as e:
        return False, f"读取失败: {e}"


def main():
    parser = argparse.ArgumentParser(
        description="研报质量评测标准文档同步更新脚本",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python scripts/update_docs.py                    运行更新
  python scripts/update_docs.py --check            检查一致性
  python scripts/update_docs.py --force             强制重新生成
  python scripts/update_docs.py --json-path ./custom.json 指定JSON路径
        """
    )
    parser.add_argument("--check", action="store_true", help="检测现有文件是否与JSON源一致（不更新）")
    parser.add_argument("--force", action="store_true", help="强制重新生成所有文件")
    parser.add_argument("--json-path", type=str, help="指定JSON文件路径（可选）")

    args = parser.parse_args()

    script_dir = Path(__file__).parent.resolve()
    project_root = script_dir.parent

    if args.json_path:
        json_path = Path(args.json_path).resolve()
    else:
        json_path = project_root / "prompts" / "evaluation_criteria.json"

    print_info(f"JSON源文件: {json_path}")

    if not os.path.exists(json_path):
        print_error(f"JSON文件不存在: {json_path}")
        sys.exit(1)

    data = load_json(json_path)

    files_to_generate = {
        "研报质量评测标准.md": generateRootCriteriaMd(data)
    }

    results = []
    for rel_path, content in files_to_generate.items():
        file_path = project_root / rel_path
        print_info(f"处理文件: {rel_path}")

        if args.check:
            is_consistent, msg = check_consistency(file_path, content)
            if is_consistent:
                print_success(f"{rel_path}: {msg}")
                results.append((rel_path, True, "一致"))
            else:
                print_warning(f"{rel_path}: {msg}")
                results.append((rel_path, False, msg))
        else:
            if not args.force and os.path.exists(file_path):
                is_consistent, _ = check_consistency(file_path, content)
                if is_consistent:
                    print_success(f"{rel_path}: 内容未变化，跳过")
                    continue

            if write_file(file_path, content):
                print_success(f"{rel_path}: 更新成功")
                results.append((rel_path, True, "已更新"))
            else:
                print_error(f"{rel_path}: 更新失败")
                results.append((rel_path, False, "更新失败"))

    if args.check:
        print("\n" + "="*50)
        inconsistent = [r for r in results if not r[1]]
        if inconsistent:
            print_warning(f"发现 {len(inconsistent)} 个文件不一致")
            for r in inconsistent:
                print(f"  - {r[0]}: {r[2]}")
        else:
            print_success("所有文件均一致")
        print("="*50)


if __name__ == "__main__":
    main()
