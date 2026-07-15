import json
from typing import Any, Dict, List


def handler(event: Any, context: Any) -> Dict[str, Any]:
    # Expect list of results from Map state
    results: List[Dict[str, Any]]
    if isinstance(event, list):
        results = event
    elif isinstance(event, dict) and "Payload" in event:
        results = event["Payload"] if isinstance(event["Payload"], list) else [event["Payload"]]
    else:
        results = [event]

    tiles = [
        {
            "tile": r.get("tile"),
            "area": r.get("area"),
            "status": r.get("status"),
        }
        for r in results
    ]

    all_ok = all(t.get("status") == "ok" for t in tiles)
    total_area = sum(float(t.get("area") or 0.0) for t in tiles)

    return {
        "summary": {
            "tiles": tiles,
            "ok": all_ok,
            "total_area": total_area,
        }
    }

