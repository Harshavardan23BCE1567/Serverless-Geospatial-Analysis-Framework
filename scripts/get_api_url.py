#!/usr/bin/env python3
"""Get API Gateway URL from stack"""
import boto3
import os

os.environ['AWS_ACCESS_KEY_ID'] = 'REPLACE_WITH_AWS_ACCESS_KEY_ID'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'JQ9emra8+usA6ZoYgHUAs9sKhijLyKRRTL9P9hq2'
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

apigateway = boto3.client('apigateway')
cf = boto3.client('cloudformation')

# Try to get from stack outputs first
try:
    stack = cf.describe_stacks(StackName='SgafStack')
    outputs = {o['OutputKey']: o['OutputValue'] for o in stack['Stacks'][0].get('Outputs', [])}
    api_url = outputs.get('ApiGatewayUrl')
    if api_url:
        print(api_url)
        exit(0)
except:
    pass

# If not in outputs, find API Gateway directly
try:
    apis = apigateway.get_rest_apis()
    for api in apis['items']:
        if 'SGAF' in api['name'] or 'Sgaf' in api['name'] or 'sgaf' in api['name'].lower():
            api_id = api['id']
            # Get stages
            stages = apigateway.get_stages(restApiId=api_id)
            stage_name = 'prod' if 'prod' in [s['stageName'] for s in stages.get('item', [])] else stages['item'][0]['stageName'] if stages.get('item') else 'prod'
            api_url = f"https://{api_id}.execute-api.us-east-1.amazonaws.com/{stage_name}"
            print(api_url)
            exit(0)
except Exception as e:
    print(f"ERROR: {e}")
    exit(1)

print("NOT_FOUND")

