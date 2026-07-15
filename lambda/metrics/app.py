import json
import os
from typing import Dict, Any
import boto3

cloudwatch = boto3.client("cloudwatch")


def handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """Emit CloudWatch metrics from Step Functions"""
    metric_name = event.get("metricName", "ProcessingEvent")
    metric_value = event.get("value", 1)
    namespace = event.get("namespace", "SGAF/Processing")
    dimensions = event.get("dimensions", {})
    
    metric_data = [{
        "MetricName": metric_name,
        "Value": float(metric_value),
        "Unit": "Count",
        "Dimensions": [{"Name": k, "Value": str(v)} for k, v in dimensions.items()],
    }]
    
    cloudwatch.put_metric_data(
        Namespace=namespace,
        MetricData=metric_data,
    )
    
    return {
        "statusCode": 200,
        "metricEmitted": True,
        "metricName": metric_name,
    }

