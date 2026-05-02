import json
from pathlib import Path
from typing import Any, Optional


def load_criteria_json(json_path: Optional[str] = None) -> dict[str, Any]:
    if json_path is None:
        base_dir = Path(__file__).parent.parent
        json_path = base_dir / "prompts" / "evaluation_criteria.json"
    else:
        json_path = Path(json_path)

    if not json_path.exists():
        raise FileNotFoundError(f"JSON文件不存在: {json_path}")

    with open(json_path, encoding="utf-8") as f:
        return json.load(f)
