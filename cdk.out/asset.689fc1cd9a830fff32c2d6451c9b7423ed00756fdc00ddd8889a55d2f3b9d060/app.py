import json
import os
import re
from typing import List, Dict, Any

import boto3

MAX_FILE_SIZE = int(os.environ.get("MAX_FILE_SIZE_BYTES", "1048576"))
MAX_ITEMS = int(os.environ.get("MAX_ITEMS", "3"))
INPUT_BUCKET = os.environ["INPUT_BUCKET"]
STATE_MACHINE_ARN = os.environ["STATE_MACHINE_ARN"]

sfn = boto3.client("stepfunctions")


def handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    # Expect S3 event; validate size and start state machine with tiny work plan
    if "Records" not in event:
        raise Exception("Expected S3 event Records")

    rec = event["Records"][0]
    key = rec["s3"]["object"]["key"]
    size = int(rec["s3"]["object"].get("size", "0"))

    if size > MAX_FILE_SIZE:
        raise Exception(f"File too large: {size} > {MAX_FILE_SIZE}")

    dataset_id = _derive_dataset_id(key)
    work_items = _derive_work_items(dataset_id)

    input_payload = {
        "datasetId": dataset_id,
        "objectKey": key,
        "workItems": work_items,
    }

    response = sfn.start_execution(
        stateMachineArn=STATE_MACHINE_ARN,
        input=json.dumps(input_payload),
    )

    return {"executionArn": response.get("executionArn"), "datasetId": dataset_id}


def _derive_dataset_id(key: str) -> str:
    m = re.search(r"ingest/([^/]+)/", key)
    return m.group(1) if m else "unknown"


def _derive_work_items(dataset_id: str) -> List[Dict[str, Any]]:
    # Hardcode ≤3 very small items
    n = min(MAX_ITEMS, 3)
    return [{"datasetId": dataset_id, "tile": i} for i in range(n)]

