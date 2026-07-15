# 🚀 How to Run SGAF Program - Complete Guide

## Quick Start

### Step 1: Run the Test Script

```powershell
cd "d:\Downloads\Serverless Geospatial Analysis Framework\Serverless Geospatial Analysis Framework"

# Set AWS credentials
$env:AWS_ACCESS_KEY_ID="REPLACE_WITH_AWS_ACCESS_KEY_ID"
$env:AWS_SECRET_ACCESS_KEY="JQ9emra8+usA6ZoYgHUAs9sKhijLyKRRTL9P9hq2"
$env:AWS_DEFAULT_REGION="us-east-1"

# Run test script
python scripts/run_and_test.py
```

This will:
1. ✅ Check stack status
2. ✅ Verify SNS subscriptions
3. ✅ Upload a test file to S3
4. ✅ Trigger Step Functions workflow
5. ✅ Monitor execution
6. ✅ Check results in S3 and DynamoDB

### Step 2: View Step Functions Graph

1. **Go to AWS Console:**
   - Open: https://console.aws.amazon.com/states/
   - Or: AWS Console → Step Functions

2. **Find State Machine:**
   - Click on "State machines"
   - Find "SgafStateMachine-*"
   - Click on it

3. **View Execution:**
   - Click on "Executions" tab
   - Find the latest execution
   - Click on it to view the graph

4. **What You'll See:**
   - **9 states** in the execution graph
   - **DynamoDB task** (MarkJobStarted) - Direct Integration ⭐
   - **S3 task** (StoreProcessingMetadata) - via Lambda ⭐
   - **SNS task** (NotifySuccess) - Direct Integration ⭐
   - **Lambda tasks** (multiple)
   - All states should be **green** (success)

### Step 3: Check SNS Email

1. **Check Your Email:**
   - Email: harshavardan.n2023@vitstudent.ac.in
   - Look for email from AWS SNS
   - Subject: "SGAF Success: Processed Dataset"
   - Contains: Dataset ID, Points, Polygons, Area

2. **If Not Received:**
   - Check spam folder
   - Verify subscription is confirmed in AWS Console
   - Go to: AWS Console → SNS → Subscriptions

### Step 4: Check Results

1. **S3 Output:**
   - Go to: AWS Console → S3
   - Find bucket: `sgafstack-outputbucket-*`
   - Navigate to `{dataset-id}/`
   - Check files:
     - `manifest.json` - Processing results
     - `processing-metadata.json` - Metadata

2. **DynamoDB:**
   - Go to: AWS Console → DynamoDB → Tables
   - Find "JobsTable-*"
   - Click "Explore table items"
   - Find your dataset ID
   - Check status and results

3. **CloudWatch Dashboard:**
   - Go to: AWS Console → CloudWatch → Dashboards
   - Open "SGAF-Monitoring"
   - View metrics and graphs

## Detailed Steps

### 1. Verify Deployment

```powershell
python scripts/run_and_test.py
```

**Expected Output:**
- Stack Status: UPDATE_COMPLETE
- State Machine ARN: arn:aws:states:us-east-1:841722555450:stateMachine:...
- Input Bucket: sgafstack-inputbucket-*
- Output Bucket: sgafstack-outputbucket-*
- SNS Topics: Success and Failure topics created
- SNS Subscriptions: Confirmed

### 2. Upload Test File

The test script automatically uploads `sample/demo.geojson` to S3, which triggers the workflow.

**Manual Upload:**
```powershell
# Get bucket name
python -c "import boto3; cf = boto3.client('cloudformation'); stack = cf.describe_stacks(StackName='SgafStack'); outputs = {o['OutputKey']: o['OutputValue'] for o in stack['Stacks'][0]['Outputs']}; print(outputs.get('InputBucketName'))"

# Upload file
aws s3 cp sample/demo.geojson s3://YOUR_INPUT_BUCKET/ingest/test-$(Get-Date -Format 'yyyyMMddHHmmss')/demo.geojson
```

### 3. Monitor Step Functions Execution

1. **AWS Console:**
   - Go to Step Functions
   - Click on state machine
   - Click on "Executions"
   - Click on latest execution
   - View graph

2. **Expected Graph:**
   ```
   EmitStartMetric (Lambda)
       ↓
   MarkJobStarted (DynamoDB) ← DIRECT INTEGRATION ⭐
       ↓
   StoreProcessingMetadata (Lambda → S3) ⭐
       ↓
   MapProcess (Map)
       ├── ProcessItem (Lambda) - Tile 0
       ├── ProcessItem (Lambda) - Tile 1
       └── ProcessItem (Lambda) - Tile 2
       ↓
   AggregateResults (Lambda)
       ↓
   UpdateDynamoDB (Lambda)
       ↓
   NotifySuccess (SNS) ← DIRECT INTEGRATION ⭐
       ↓
   EmitCompleteMetric (Lambda)
   ```

### 4. Check Execution Status

```powershell
python scripts/check_execution_error.py
```

This will show:
- Execution status
- Any errors
- State transitions
- Service integrations

### 5. Verify Results

**Check S3:**
```powershell
# List files in output bucket
aws s3 ls s3://sgafstack-outputbucket-*/YOUR_DATASET_ID/

# Download manifest
aws s3 cp s3://sgafstack-outputbucket-*/YOUR_DATASET_ID/manifest.json -
```

**Check DynamoDB:**
```powershell
# Query DynamoDB (using Python)
python -c "import boto3; dynamodb = boto3.resource('dynamodb'); cf = boto3.client('cloudformation'); table_name = cf.describe_stack_resources(StackName='SgafStack', LogicalResourceId='JobsTable')['StackResources'][0]['PhysicalResourceId']; table = dynamodb.Table(table_name); response = table.scan(); print(response['Items'])"
```

## Services in Step Functions Graph

The graph shows these **service integrations**:

1. **DynamoDB** - MarkJobStarted (Direct Integration) ⭐
2. **S3** - StoreProcessingMetadata (via Lambda) ⭐
3. **SNS** - NotifySuccess (Direct Integration) ⭐
4. **Lambda** - Multiple Lambda invocations:
   - EmitStartMetric
   - ProcessItem (x3)
   - StoreProcessingMetadata
   - AggregateResults
   - UpdateDynamoDB
   - EmitCompleteMetric
5. **CloudWatch** - Metrics (via Lambda)

## Troubleshooting

### Step Functions Execution Fails

**Check Error:**
```powershell
python scripts/check_execution_error.py
```

**Common Issues:**
- JSONPath errors: Fixed in latest deployment
- Permission errors: Check IAM roles
- Timeout errors: Check Lambda timeout settings

### SNS Email Not Received

**Verify Subscription:**
1. Go to AWS Console → SNS → Subscriptions
2. Check if subscription is "Confirmed"
3. If "Pending Confirmation", check email and click confirmation link

**Resubscribe:**
```powershell
python -c "import boto3; sns = boto3.client('sns'); topics = sns.list_topics(); success_arn = [t['TopicArn'] for t in topics.get('Topics', []) if 'SgafSuccess' in t['TopicArn']][0]; sns.subscribe(TopicArn=success_arn, Protocol='email', Endpoint='harshavardan.n2023@vitstudent.ac.in'); print('Resubscription sent')"
```

### API Gateway Not Found

The API Gateway might not be deployed yet. You can:
1. Check CloudFormation stack outputs
2. Check API Gateway console
3. Redeploy if needed: `npx --yes aws-cdk@2 deploy --require-approval never`

## Running Program Again

### Quick Run

```powershell
# Set credentials
$env:AWS_ACCESS_KEY_ID="REPLACE_WITH_AWS_ACCESS_KEY_ID"
$env:AWS_SECRET_ACCESS_KEY="JQ9emra8+usA6ZoYgHUAs9sKhijLyKRRTL9P9hq2"
$env:AWS_DEFAULT_REGION="us-east-1"

# Run test
python scripts/run_and_test.py

# Check Step Functions graph in AWS Console
# Check email for SNS notification
# Check S3 and DynamoDB for results
```

### Detailed Run

1. **Run Test Script:**
   ```powershell
   python scripts/run_and_test.py
   ```

2. **View Step Functions Graph:**
   - AWS Console → Step Functions
   - View execution graph
   - Verify all services are visible

3. **Check Results:**
   - S3 output bucket
   - DynamoDB table
   - Email notification
   - CloudWatch dashboard

## Summary

### What You'll See

1. **Step Functions Graph:**
   - 9 states visible
   - DynamoDB direct integration
   - SNS direct integration
   - S3 via Lambda
   - Multiple Lambda invocations

2. **SNS Email:**
   - Success notification
   - Dataset ID and results

3. **S3 Output:**
   - manifest.json with results
   - processing-metadata.json with metadata

4. **DynamoDB:**
   - Job record with status and results

5. **CloudWatch:**
   - Metrics and graphs
   - Execution logs

### All Services Working

- ✅ S3 - Input/Output buckets
- ✅ DynamoDB - Job metadata (Direct Integration)
- ✅ Lambda - 7 functions
- ✅ Step Functions - State machine
- ✅ SNS - Email notifications (Direct Integration)
- ✅ EventBridge - Event monitoring
- ✅ CloudWatch - Metrics and logs
- ✅ Systems Manager - Parameter Store
- ✅ SQS - Dead Letter Queue
- ✅ X-Ray - Distributed tracing
- ✅ IAM - Permissions
- ✅ CloudFormation - Infrastructure

---

**Ready to run! Follow the steps above to execute the complete program! 🚀**

