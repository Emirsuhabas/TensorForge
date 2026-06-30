#!/usr/bin/env python3
import json
import sys
from pathlib import Path

from core.calculator import calculate_tensor


def main():
    if len(sys.argv) != 2:
        print(json.dumps({"status": "error", "message": "Usage: python calculate.py input.json", "details": []}))
        return 1

    input_path = Path(sys.argv[1])
    try:
        payload = json.loads(input_path.read_text(encoding="utf-8"))
        result = calculate_tensor(
            dimension=payload.get("dimension"),
            coordinates=payload.get("coordinates"),
            metric_matrix=payload.get("metricMatrix"),
            selected_outputs=payload.get("selectedOutputs", []),
            simplify=payload.get("simplify", True),
        )
        print(json.dumps(result, ensure_ascii=False))
        return 0 if result.get("status") == "success" else 2
    except Exception as exc:
        print(json.dumps({"status": "error", "message": "Tensor engine crashed.", "details": [str(exc)]}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
