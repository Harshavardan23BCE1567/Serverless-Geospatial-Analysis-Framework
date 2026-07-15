import json
import os
from typing import Dict, Any
import boto3
from datetime import datetime

OUTPUT_BUCKET = os.environ.get("OUTPUT_BUCKET", "")
s3 = boto3.client("s3")


def handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """Store processing metadata in S3"""
    dataset_id = event.get("datasetId", "unknown")
    num_tiles = event.get("numTiles", 3)
    
    if not OUTPUT_BUCKET:
        return {"statusCode": 500, "error": "OUTPUT_BUCKET not configured"}
    
    metadata = {
        "datasetId": dataset_id,
        "numTiles": num_tiles,
        "processedAt": datetime.utcnow().isoformat(),
        "source": "StepFunctions",
    }
    
    key = f"{dataset_id}/processing-metadata.json"
    
    try:
        s3.put_object(
            Bucket=OUTPUT_BUCKET,
            Key=key,
            Body=json.dumps(metadata).encode("utf-8"),
            ContentType="application/json"
        )
        return {
            "statusCode": 200,
            "datasetId": dataset_id,
            "key": key,
            "message": "Metadata stored successfully"
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "error": str(e)
        }

