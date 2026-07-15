import json
import os
from typing import Any, Dict, List
import boto3

OUTPUT_BUCKET = os.environ.get("OUTPUT_BUCKET", "")
s3 = boto3.client("s3")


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

    summary = {
        "tiles": tiles,
        "ok": all_ok,
        "total_area": total_area,
    }

    # Best-effort write manifest to S3 for demo visibility (free-tier tiny object)
    try:
        dataset_id = _first_dataset_id(results)
        if OUTPUT_BUCKET and dataset_id:
            key = f"{dataset_id}/manifest.json"
            s3.put_object(Bucket=OUTPUT_BUCKET, Key=key, Body=json.dumps(summary).encode("utf-8"), ContentType="application/json")
    except Exception:
        # Keep Lambda tiny: swallow write errors to avoid failing the workflow
        pass

    return {"summary": summary}


def _first_dataset_id(results: List[Dict[str, Any]]) -> str:
    for r in results:
        val = r.get("datasetId")
        if isinstance(val, str) and val:
            return val
    return ""

