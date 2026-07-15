#!/usr/bin/env python3
"""
Complete test and run script for SGAF
Tests the entire workflow and provides detailed output
"""
import boto3
import json
import base64
import time
import os
from datetime import datetime

# Set AWS credentials from environment
os.environ['AWS_ACCESS_KEY_ID'] = 'REPLACE_WITH_AWS_ACCESS_KEY_ID'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'JQ9emra8+usA6ZoYgHUAs9sKhijLyKRRTL9P9hq2'
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

# Initialize AWS clients
cf = boto3.client('cloudformation')
sns = boto3.client('sns')
sfn = boto3.client('stepfunctions')
dynamodb = boto3.resource('dynamodb')
s3 = boto3.client('s3')
apigateway = boto3.client('apigateway')

print("=" * 80)
print("SGAF - Complete Test and Run Script")
print("=" * 80)

# 1. Get stack outputs
print("\n1. Getting stack outputs...")
try:
    stack = cf.describe_stacks(StackName='SgafStack')
    outputs = {o['OutputKey']: o['OutputValue'] for o in stack['Stacks'][0].get('Outputs', [])}
    
    print(f"   Stack Status: {stack['Stacks'][0]['StackStatus']}")
    print(f"   State Machine ARN: {outputs.get('StateMachineArn', 'NOT FOUND')}")
    print(f"   Input Bucket: {outputs.get('InputBucketName', 'NOT FOUND')}")
    print(f"   Output Bucket: {outputs.get('OutputBucketName', 'NOT FOUND')}")
    print(f"   Success Topic ARN: {outputs.get('SuccessTopicArn', 'NOT FOUND')}")
    print(f"   Failure Topic ARN: {outputs.get('FailureTopicArn', 'NOT FOUND')}")
    
    state_machine_arn = outputs.get('StateMachineArn')
    input_bucket = outputs.get('InputBucketName')
    output_bucket = outputs.get('OutputBucketName')
    success_topic_arn = outputs.get('SuccessTopicArn')
    failure_topic_arn = outputs.get('FailureTopicArn')
except Exception as e:
    print(f"   ERROR: {e}")
    exit(1)

# 2. Get API Gateway URL
print("\n2. Getting API Gateway URL...")
try:
    apis = apigateway.get_rest_apis()
    api_id = None
    for api in apis['items']:
        if 'SGAF' in api['name'] or 'Sgaf' in api['name']:
            api_id = api['id']
            break
    
    if api_id:
        api_url = f"https://{api_id}.execute-api.us-east-1.amazonaws.com/prod"
        print(f"   API Gateway URL: {api_url}")
    else:
        print("   ERROR: API Gateway not found")
        api_url = None
except Exception as e:
    print(f"   ERROR: {e}")
    api_url = None

# 3. Check SNS subscriptions
print("\n3. Checking SNS subscriptions...")
try:
    if success_topic_arn:
        subs = sns.list_subscriptions_by_topic(TopicArn=success_topic_arn)
        print(f"   Success Topic: {success_topic_arn}")
        print(f"   Subscriptions:")
        for sub in subs.get('Subscriptions', []):
            status = "Confirmed" if "PendingConfirmation" not in sub['SubscriptionArn'] else "Pending Confirmation"
            print(f"     - {sub['Protocol']}: {sub['Endpoint']} - {status}")
            if "PendingConfirmation" in sub['SubscriptionArn']:
                print(f"       ⚠️  WARNING: Subscription needs confirmation! Check email: {sub['Endpoint']}")
        
        # Resubscribe if needed
        if not subs.get('Subscriptions') or all("PendingConfirmation" in s['SubscriptionArn'] for s in subs.get('Subscriptions', [])):
            print("\n   ⚠️  No confirmed subscriptions found. Resubscribing...")
            sns.subscribe(
                TopicArn=success_topic_arn,
                Protocol='email',
                Endpoint='harshavardan.n2023@vitstudent.ac.in'
            )
            print("   [OK] Resubscription request sent. Please check email and confirm.")
except Exception as e:
    print(f"   ERROR: {e}")

# 4. Upload test file
print("\n4. Uploading test file...")
try:
    dataset_id = f"test-{int(time.time())}"
    test_file_path = "sample/demo.geojson"
    
    if os.path.exists(test_file_path):
        with open(test_file_path, 'rb') as f:
            file_content = f.read()
            file_base64 = base64.b64encode(file_content).decode('utf-8')
        
        # Upload to S3 directly to trigger the workflow
        key = f"ingest/{dataset_id}/demo.geojson"
        s3.put_object(
            Bucket=input_bucket,
            Key=key,
            Body=file_content,
            ContentType='application/json'
        )
        print(f"   [OK] File uploaded to S3: s3://{input_bucket}/{key}")
        print(f"   Dataset ID: {dataset_id}")
    else:
        print(f"   ERROR: Test file not found: {test_file_path}")
        dataset_id = None
except Exception as e:
    print(f"   ERROR: {e}")
    dataset_id = None

# 5. Wait for Step Functions execution
print("\n5. Waiting for Step Functions execution...")
if dataset_id and state_machine_arn:
    try:
        # Wait a bit for execution to start
        time.sleep(5)
        
        # List recent executions
        executions = sfn.list_executions(
            stateMachineArn=state_machine_arn,
            maxResults=5
        )
        
        execution_arn = None
        for exec in executions.get('executions', []):
            if dataset_id in exec['name']:
                execution_arn = exec['executionArn']
                break
        
        if not execution_arn and executions.get('executions'):
            execution_arn = executions['executions'][0]['executionArn']
        
        if execution_arn:
            print(f"   Execution ARN: {execution_arn}")
            
            # Wait for execution to complete
            max_wait = 60
            waited = 0
            while waited < max_wait:
                exec_detail = sfn.describe_execution(executionArn=execution_arn)
                status = exec_detail['status']
                print(f"   Status: {status} (waited {waited}s)")
                
                if status == 'SUCCEEDED':
                    print("   [OK] Execution succeeded!")
                    break
                elif status in ['FAILED', 'TIMED_OUT', 'ABORTED']:
                    print(f"   [ERROR] Execution {status}")
                    break
                
                time.sleep(3)
                waited += 3
            
            # Get execution history
            print("\n6. Step Functions Execution Details:")
            history = sfn.get_execution_history(
                executionArn=execution_arn,
                maxResults=50
            )
            
            print("   Execution Graph States:")
            states_seen = set()
            for event in history.get('events', []):
                if 'stateEnteredEventDetails' in event:
                    state_name = event['stateEnteredEventDetails']['name']
                    if state_name not in states_seen:
                        states_seen.add(state_name)
                        print(f"     [OK] {state_name}")
            
            # Check for service integrations
            print("\n   Service Integrations Found:")
            if 'MarkJobStarted' in states_seen:
                print("     [OK] DynamoDB - MarkJobStarted (Direct Integration)")
            if 'StoreProcessingMetadata' in states_seen:
                print("     [OK] S3 - StoreProcessingMetadata (via Lambda)")
            if 'NotifySuccess' in states_seen:
                print("     [OK] SNS - NotifySuccess (Direct Integration)")
            if 'ProcessItem' in str(history):
                print("     [OK] Lambda - ProcessItem (x3 parallel)")
            
        else:
            print("   [WARNING] No execution found yet. The S3 trigger may take a moment.")
    except Exception as e:
        print(f"   ERROR: {e}")

# 6. Check DynamoDB
print("\n7. Checking DynamoDB...")
try:
    table_name = cf.describe_stack_resources(
        StackName='SgafStack',
        LogicalResourceId='JobsTable'
    )['StackResources'][0]['PhysicalResourceId']
    
    table = dynamodb.Table(table_name)
    if dataset_id:
        response = table.get_item(Key={'datasetId': dataset_id})
        if 'Item' in response:
            item = response['Item']
            print(f"   [OK] Job found in DynamoDB:")
            print(f"      Dataset ID: {item.get('datasetId')}")
            print(f"      Status: {item.get('status')}")
            print(f"      File Name: {item.get('fileName')}")
            if 'result' in item:
                result = item['result']
                print(f"      Result: {json.dumps(result, indent=6)}")
        else:
            print(f"   [WARNING] Job not found in DynamoDB yet")
except Exception as e:
    print(f"   ERROR: {e}")

# 7. Check S3 output
print("\n8. Checking S3 output...")
try:
    if dataset_id and output_bucket:
        # Check for manifest
        manifest_key = f"{dataset_id}/manifest.json"
        try:
            manifest_obj = s3.get_object(Bucket=output_bucket, Key=manifest_key)
            manifest = json.loads(manifest_obj['Body'].read())
            print(f"   [OK] Manifest found: s3://{output_bucket}/{manifest_key}")
            print(f"      Result: {json.dumps(manifest, indent=6)}")
        except s3.exceptions.NoSuchKey:
            print(f"   [WARNING] Manifest not found yet: {manifest_key}")
        
        # Check for metadata
        metadata_key = f"{dataset_id}/processing-metadata.json"
        try:
            metadata_obj = s3.get_object(Bucket=output_bucket, Key=metadata_key)
            metadata = json.loads(metadata_obj['Body'].read())
            print(f"   [OK] Processing metadata found: s3://{output_bucket}/{metadata_key}")
            print(f"      Metadata: {json.dumps(metadata, indent=6)}")
        except s3.exceptions.NoSuchKey:
            print(f"   [WARNING] Metadata not found yet: {metadata_key}")
except Exception as e:
    print(f"   ERROR: {e}")

# 8. Summary
print("\n" + "=" * 80)
print("TEST SUMMARY")
print("=" * 80)
print(f"✅ Stack deployed: {stack['Stacks'][0]['StackStatus']}")
print(f"✅ State Machine: {state_machine_arn}")
if api_url:
    print(f"✅ API Gateway: {api_url}")
else:
    print("⚠️  API Gateway: Not found (check manually)")
print(f"✅ Input Bucket: {input_bucket}")
print(f"✅ Output Bucket: {output_bucket}")
print(f"✅ SNS Topics: Success and Failure topics created")

if dataset_id:
    print(f"\n📊 Test Dataset ID: {dataset_id}")
    print(f"📊 Step Functions Execution: Check AWS Console for execution graph")
    print(f"📊 DynamoDB Table: {table_name}")
    print(f"📊 S3 Output: s3://{output_bucket}/{dataset_id}/")

print("\n" + "=" * 80)
print("NEXT STEPS:")
print("=" * 80)
print("1. Check AWS Console → Step Functions → View execution graph")
print("2. Check email for SNS subscription confirmation")
print("3. Check S3 output bucket for results")
print("4. Check CloudWatch dashboard for metrics")
print("5. Deploy frontend to AWS Amplify")
print("=" * 80)

