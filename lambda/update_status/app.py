import json
import os
from typing import Dict, Any
import boto3
from datetime import datetime

DYNAMODB_TABLE = os.environ["DYNAMODB_TABLE"]
OUTPUT_BUCKET = os.environ["OUTPUT_BUCKET"]

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(DYNAMODB_TABLE)
s3 = boto3.client("s3")


def handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """Update DynamoDB with job status from Step Functions"""
    dataset_id = event.get("datasetId", "unknown")
    status = event.get("status", "COMPLETED")
    result = event.get("result")
    error = event.get("error")
    
    update_expr = "SET #status = :status, updatedAt = :updatedAt"
    expr_attrs = {
        ":status": status,
        ":updatedAt": datetime.utcnow().isoformat(),
    }
    expr_names = {"#status": "status"}
    
    if result:
        update_expr += ", #result = :result"
        expr_attrs[":result"] = result
        expr_names["#result"] = "result"
        
        # Also store manifest key for easy access
        manifest_key = f"{dataset_id}/manifest.json"
        update_expr += ", manifestKey = :manifestKey"
        expr_attrs[":manifestKey"] = manifest_key
    
    if error:
        update_expr += ", #error = :error"
        expr_attrs[":error"] = error
        expr_names["#error"] = "error"
    
    table.update_item(
        Key={"datasetId": dataset_id},
        UpdateExpression=update_expr,
        ExpressionAttributeNames=expr_names,
        ExpressionAttributeValues=expr_attrs,
    )
    
    return {"statusCode": 200, "datasetId": dataset_id}

