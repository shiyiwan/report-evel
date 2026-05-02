"""研报评测技能包"""

from .criteria_generator import load_criteria_json
from .document_parser import DocumentParser
from .report_evaluator import ReportEvaluator

__version__ = "1.0.0"
__all__ = [
    "DocumentParser",
    "ReportEvaluator",
    "load_criteria_json",
]
