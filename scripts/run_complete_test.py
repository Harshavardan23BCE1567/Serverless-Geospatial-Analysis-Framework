#!/usr/bin/env python3
"""
Complete test script - Runs the entire program and shows results
"""
import boto3
import json
import base64
import time
import os
import sys

# Set encoding to UTF-8
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Set AWS credentials
os.environ['AWS_ACCESS_KEY_ID'] = 'REPLACE_WITH_AWS_ACCESS_KEY_ID'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'JQ9emra8+usA6ZoYgHUAs9sKhijLyKRRTL9P9hq2'
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

# Initialize clients
cf = boto3.client('cloudformation')
s3 = boto3.client('s3')
sfn = boto3.client('stepfunctions')
dynamodb = boto3.resource('dynamodb')
sns = boto3.client('sns')

print("=" * 80)
print("SGAF - Complete Program Test")
print("=" * 80)

# 1. Get stack information
print("\n[1/8] Getting stack information...")
try:
    stack = cf.describe_stacks(StackName='SgafStack')
    outputs = {o['OutputKey']: o['OutputValue'] for o in stack['Stacks'][0].get('Outputs', [])}
    state_machine_arn = outputs.get('StateMachineArn')
    input_bucket = outputs.get('InputBucketName')
    output_bucket = outputs.get('OutputBucketName')
    success_topic_arn = outputs.get('SuccessTopicArn')
    
    print(f"   Stack Status: {stack['Stacks'][0]['StackStatus']}")
    print(f"   State Machine: {state_machine_arn}")
    print(f"   Input Bucket: {input_bucket}")
    print(f"   Output Bucket: {output_bucket}")
except Exception as e:
    print(f"   ERROR: {e}")
    sys.exit(1)

# 2. Check SNS subscriptions
print("\n[2/8] Checking SNS subscriptions...")
try:
    if success_topic_arn:
        subs = sns.list_subscriptions_by_topic(TopicArn=success_topic_arn)
        print(f"   Success Topic: {success_topic_arn}")
        confirmed = [s for s in subs.get('Subscriptions', []) if 'PendingConfirmation' not in s.get('SubscriptionArn', '')]
        pending = [s for s in subs.get('Subscriptions', []) if 'PendingConfirmation' in s.get('SubscriptionArn', '')]
        print(f"   Confirmed Subscriptions: {len(confirmed)}")
        print(f"   Pending Subscriptions: {len(pending)}")
        for sub in confirmed:
            print(f"     - {sub['Endpoint']} (Confirmed)")
        for sub in pending:
            print(f"     - {sub['Endpoint']} (Pending - check email)")
except Exception as e:
    print(f"   ERROR: {e}")

# 3. Upload test file
print("\n[3/8] Uploading test file...")
dataset_id = f"test-{int(time.time())}"
test_file = "sample/demo.geojson"

try:
    if os.path.exists(test_file):
        with open(test_file, 'rb') as f:
            file_content = f.read()
        
        key = f"ingest/{dataset_id}/demo.geojson"
        s3.put_object(
            Bucket=input_bucket,
            Key=key,
            Body=file_content,
            ContentType='application/json'
        )
        print(f"   File uploaded: s3://{input_bucket}/{key}")
        print(f"   Dataset ID: {dataset_id}")
    else:
        print(f"   ERROR: Test file not found: {test_file}")
        sys.exit(1)
except Exception as e:
    print(f"   ERROR: {e}")
    sys.exit(1)

# 4. Wait for execution to start
print("\n[4/8] Waiting for Step Functions execution to start...")
time.sleep(5)

# 5. Monitor execution
print("\n[5/8] Monitoring Step Functions execution...")
execution_arn = None
try:
    executions = sfn.list_executions(
        stateMachineArn=state_machine_arn,
        maxResults=5
    )
    
    if executions.get('executions'):
        execution_arn = executions['executions'][0]['executionArn']
        print(f"   Execution ARN: {execution_arn}")
        
        # Wait for execution
        max_wait = 90
        waited = 0
        while waited < max_wait:
            exec_detail = sfn.describe_execution(executionArn=execution_arn)
            status = exec_detail['status']
            print(f"   Status: {status} (waited {waited}s)", end='\r')
            
            if status == 'SUCCEEDED':
                print(f"\n   [SUCCESS] Execution completed successfully!")
                break
            elif status in ['FAILED', 'TIMED_OUT', 'ABORTED']:
                print(f"\n   [FAILED] Execution {status}")
                break
            
            time.sleep(3)
            waited += 3
        print()
        
        # Get execution history
        print("\n[6/8] Analyzing execution graph...")
        history = sfn.get_execution_history(
            executionArn=execution_arn,
            maxResults=100
        )
        
        states_executed = set()
        for event in history.get('events', []):
            if 'stateEnteredEventDetails' in event:
                state_name = event['stateEnteredEventDetails']['name']
                states_executed.add(state_name)
        
        print(f"   States Executed: {len(states_executed)}")
        print("   State List:")
        for state in sorted(states_executed):
            print(f"     - {state}")
        
        # Check for service integrations
        print("\n   Service Integrations Found:")
        if 'MarkJobStarted' in states_executed:
            print("     [OK] DynamoDB - MarkJobStarted (Direct Integration)")
        if 'StoreProcessingMetadata' in states_executed:
            print("     [OK] S3 - StoreProcessingMetadata (via Lambda)")
        if 'NotifySuccess' in states_executed:
            print("     [OK] SNS - NotifySuccess (Direct Integration)")
        if 'ProcessItem' in states_executed:
            print("     [OK] Lambda - ProcessItem (x3 parallel)")
        if 'AggregateResults' in states_executed:
            print("     [OK] Lambda - AggregateResults")
        if 'UpdateDynamoDB' in states_executed:
            print("     [OK] Lambda - UpdateDynamoDB")
        if 'EmitStartMetric' in states_executed:
            print("     [OK] Lambda - EmitStartMetric")
        if 'EmitCompleteMetric' in states_executed:
            print("     [OK] Lambda - EmitCompleteMetric")
        
        print(f"\n   Execution Graph URL:")
        print(f"   https://console.aws.amazon.com/states/home?region=us-east-1#/executions/details/{execution_arn}")
        
except Exception as e:
    print(f"   ERROR: {e}")

# 6. Check S3 output
print("\n[7/8] Checking S3 output...")
try:
    manifest_key = f"{dataset_id}/manifest.json"
    try:
        manifest_obj = s3.get_object(Bucket=output_bucket, Key=manifest_key)
        manifest = json.loads(manifest_obj['Body'].read().decode('utf-8'))
        print(f"   [OK] Manifest found: s3://{output_bucket}/{manifest_key}")
        print(f"   Dataset ID: {manifest.get('datasetId')}")
        print(f"   Status: {'OK' if manifest.get('ok') else 'FAILED'}")
        print(f"   Point Count: {manifest.get('pointCount', 0)}")
        print(f"   Polygon Count: {manifest.get('polygonCount', 0)}")
        print(f"   Polygon Area: {manifest.get('polygonArea', 0)}")
    except s3.exceptions.NoSuchKey:
        print(f"   [WARNING] Manifest not found yet")
    
    metadata_key = f"{dataset_id}/processing-metadata.json"
    try:
        metadata_obj = s3.get_object(Bucket=output_bucket, Key=metadata_key)
        metadata = json.loads(metadata_obj['Body'].read().decode('utf-8'))
        print(f"   [OK] Processing metadata found: s3://{output_bucket}/{metadata_key}")
    except s3.exceptions.NoSuchKey:
        print(f"   [WARNING] Processing metadata not found yet")
except Exception as e:
    print(f"   ERROR: {e}")

# 7. Check DynamoDB
print("\n[8/8] Checking DynamoDB...")
try:
    table_resources = cf.describe_stack_resources(
        StackName='SgafStack',
        LogicalResourceId='JobsTable'
    )
    if table_resources.get('StackResources'):
        table_name = table_resources['StackResources'][0]['PhysicalResourceId']
        table = dynamodb.Table(table_name)
        response = table.get_item(Key={'datasetId': dataset_id})
        if 'Item' in response:
            item = response['Item']
            print(f"   [OK] Job found in DynamoDB")
            print(f"   Status: {item.get('status')}")
            print(f"   File Name: {item.get('fileName')}")
        else:
            print(f"   [WARNING] Job not found in DynamoDB yet")
except Exception as e:
    print(f"   ERROR: {e}")

# Summary
print("\n" + "=" * 80)
print("TEST SUMMARY")
print("=" * 80)
print(f"[OK] Stack Status: {stack['Stacks'][0]['StackStatus']}")
print(f"[OK] State Machine: {state_machine_arn}")
print(f"[OK] Input Bucket: {input_bucket}")
print(f"[OK] Output Bucket: {output_bucket}")
print(f"[OK] Dataset ID: {dataset_id}")

if execution_arn:
    print(f"\n[INFO] Step Functions Execution:")
    print(f"  Execution ARN: {execution_arn}")
    print(f"  View Graph: https://console.aws.amazon.com/states/home?region=us-east-1#/executions/details/{execution_arn}")

print(f"\n[INFO] S3 Output:")
print(f"  Manifest: s3://{output_bucket}/{dataset_id}/manifest.json")
print(f"  Metadata: s3://{output_bucket}/{dataset_id}/processing-metadata.json")

print(f"\n[INFO] SNS Email:")
print(f"  Check: harshavardan.n2023@vitstudent.ac.in")
print(f"  Subject: SGAF Success: Processed Dataset")

print("\n" + "=" * 80)
print("NEXT STEPS:")
print("=" * 80)
print("1. View Step Functions Graph:")
print(f"   https://console.aws.amazon.com/states/home?region=us-east-1#/executions/details/{execution_arn if execution_arn else 'YOUR_EXECUTION_ARN'}")
print("2. Check SNS email: harshavardan.n2023@vitstudent.ac.in")
print("3. Check S3 output bucket for results")
print("4. Check DynamoDB table for job records")
print("5. Check CloudWatch dashboard for metrics")
print("=" * 80)

