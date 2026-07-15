# Complete Walkthrough - How to Run SGAF Program

## Overview

This guide will walk you through running the entire SGAF (Serverless Geospatial Analysis Framework) program, checking all functionalities, and viewing the Step Functions state machine graph.

## Prerequisites

- AWS Account with credentials configured
- Python 3.12+ installed
- Node.js 18+ installed
- AWS CLI installed (optional, for manual checks)

## Step 1: Verify Deployment

### Check Stack Status

```powershell
cd "d:\Downloads\Serverless Geospatial Analysis Framework\Serverless Geospatial Analysis Framework"
$env:AWS_ACCESS_KEY_ID="REPLACE_WITH_AWS_ACCESS_KEY_ID"
$env:AWS_SECRET_ACCESS_KEY="JQ9emra8+usA6ZoYgHUAs9sKhijLyKRRTL9P9hq2"
$env:AWS_DEFAULT_REGION="us-east-1"

python scripts/run_and_test.py
```

This script will:
- Check stack status
- Verify SNS subscriptions
- Upload a test file
- Monitor Step Functions execution
- Check results in S3 and DynamoDB

## Step 2: Run Complete Test

### Option A: Using the Test Script (Recommended)

```powershell
python scripts/run_and_test.py
```

### Option B: Manual Test via API

1. **Get API Gateway URL:**
   ```powershell
   python -c "import boto3; cf = boto3.client('cloudformation'); stack = cf.describe_stacks(StackName='SgafStack'); outputs = {o['OutputKey']: o['OutputValue'] for o in stack['Stacks'][0]['Outputs']}; print('API URL:', outputs.get('ApiGatewayUrl', 'NOT FOUND'))"
   ```

2. **Upload File:**
   ```powershell
   $apiUrl = "YOUR_API_GATEWAY_URL"
   $fileContent = [Convert]::ToBase64String([System.IO.File]::ReadAllBytes("sample/demo.geojson"))
   $body = @{
       datasetId = "test-$(Get-Date -Format 'yyyyMMddHHmmss')"
       fileName = "demo.geojson"
       fileType = "geojson"
       fileContent = $fileContent
   } | ConvertTo-Json
   
   Invoke-RestMethod -Uri "$apiUrl/upload" -Method POST -Body $body -ContentType "application/json"
   ```

3. **Check Status:**
   ```powershell
   $datasetId = "YOUR_DATASET_ID"
   Invoke-RestMethod -Uri "$apiUrl/status/$datasetId" -Method GET
   ```

### Option C: Upload Directly to S3

```powershell
python scripts/run_and_test.py
```

This will upload to S3, which triggers the workflow automatically.

## Step 3: View Step Functions State Machine Graph

### Method 1: AWS Console (Recommended)

1. **Go to AWS Console:**
   - Open: https://console.aws.amazon.com/states/
   - Or: AWS Console → Step Functions

2. **Find State Machine:**
   - Click on "State machines"
   - Find "SgafStateMachine-*"
   - Click on it

3. **View Execution:**
   - Click on "Executions" tab
   - Find your execution (latest one)
   - Click on it

4. **View Graph:**
   - You'll see the execution graph
   - All states are visible
   - Green = Success, Red = Failed

### Method 2: Using AWS CLI

```powershell
# Get execution ARN
aws stepfunctions list-executions --state-machine-arn "YOUR_STATE_MACHINE_ARN" --max-results 1

# Get execution details
aws stepfunctions describe-execution --execution-arn "YOUR_EXECUTION_ARN"
```

### Expected Graph Structure

The Step Functions graph should show:

```
1. EmitStartMetric (Lambda)
   ↓
2. MarkJobStarted (DynamoDB) ← DIRECT INTEGRATION ⭐
   ↓
3. StoreProcessingMetadata (Lambda → S3) ⭐
   ↓
4. MapProcess (Map State)
   ├── ProcessItem (Lambda) - Tile 0
   ├── ProcessItem (Lambda) - Tile 1
   └── ProcessItem (Lambda) - Tile 2
   ↓
5. AggregateResults (Lambda)
   ↓
6. UpdateDynamoDB (Lambda)
   ↓
7. NotifySuccess (SNS) ← DIRECT INTEGRATION ⭐
   ↓
8. EmitCompleteMetric (Lambda)
```

### Services Visible in Graph

- ✅ **DynamoDB** - MarkJobStarted (Direct Integration)
- ✅ **S3** - StoreProcessingMetadata (via Lambda)
- ✅ **SNS** - NotifySuccess (Direct Integration)
- ✅ **Lambda** - Multiple Lambda invocations
- ✅ **CloudWatch** - Metrics (via Lambda)

## Step 4: Check SNS Email Notifications

### Verify SNS Subscriptions

1. **Check AWS Console:**
   - Go to: AWS Console → SNS → Subscriptions
   - Verify subscriptions are "Confirmed"
   - Email: harshavardan.n2023@vitstudent.ac.in

2. **Check Email:**
   - Open your email inbox
   - Look for email from AWS SNS
   - Subject: "SGAF Success: Processed Dataset"
   - Contains: Dataset ID, Points, Polygons, Area

### If Email Not Received

1. **Check Spam Folder:**
   - SNS emails sometimes go to spam

2. **Verify Subscription:**
   - Go to AWS Console → SNS → Subscriptions
   - Check if subscription is "Confirmed"
   - If "Pending Confirmation", check email and click confirmation link

3. **Resubscribe if Needed:**
   ```powershell
   python -c "import boto3; sns = boto3.client('sns'); topics = sns.list_topics(); success_arn = [t['TopicArn'] for t in topics.get('Topics', []) if 'SgafSuccess' in t['TopicArn']][0]; sns.subscribe(TopicArn=success_arn, Protocol='email', Endpoint='harshavardan.n2023@vitstudent.ac.in'); print('Resubscription sent')"
   ```

## Step 5: Check Results

### Check S3 Output

1. **AWS Console:**
   - Go to: AWS Console → S3
   - Find output bucket: `sgafstack-outputbucket-*`
   - Navigate to `{dataset-id}/`
   - Check files:
     - `manifest.json` - Processing results
     - `processing-metadata.json` - Metadata

2. **Using AWS CLI:**
   ```powershell
   aws s3 ls s3://sgafstack-outputbucket-*/YOUR_DATASET_ID/
   aws s3 cp s3://sgafstack-outputbucket-*/YOUR_DATASET_ID/manifest.json -
   ```

### Check DynamoDB

1. **AWS Console:**
   - Go to: AWS Console → DynamoDB → Tables
   - Find "JobsTable-*"
   - Click "Explore table items"
   - Find your dataset ID
   - Check status and results

2. **Using Script:**
   ```powershell
   python scripts/run_and_test.py
   ```

### Check CloudWatch Dashboard

1. **AWS Console:**
   - Go to: AWS Console → CloudWatch → Dashboards
   - Open "SGAF-Monitoring"
   - View all widgets and metrics

## Step 6: Deploy and Run Frontend

### Option A: AWS Amplify (Recommended)

1. **Prepare Frontend:**
   ```powershell
   python scripts/run_and_test.py
   # Get API Gateway URL from output
   # Update frontend/app.js with API URL
   ```

2. **Update API URL in Frontend:**
   ```powershell
   # Get API URL
   $apiUrl = "YOUR_API_GATEWAY_URL"
   
   # Update app.js
   $appJs = Get-Content frontend/app.js -Raw
   $appJs = $appJs -replace "const API_URL = 'YOUR_API_GATEWAY_URL';", "const API_URL = '$apiUrl';"
   Set-Content frontend/app.js -Value $appJs
   ```

3. **Create Zip for Amplify:**
   ```powershell
   cd frontend
   Compress-Archive -Path * -DestinationPath ..\frontend.zip
   cd ..
   ```

4. **Deploy to Amplify:**
   - Go to: https://console.aws.amazon.com/amplify
   - Click "New app" → "Host web app"
   - Choose "Deploy without Git provider"
   - Upload `frontend.zip`
   - App name: `sgaf-frontend`
   - Click "Save and deploy"

5. **Access Frontend:**
   - Get frontend URL from Amplify Console
   - Open in browser
   - Upload a file
   - View results

### Option B: S3 Static Website

```powershell
.\scripts\s3-static-hosting.ps1
```

## Step 7: Verify All Functionalities

### Checklist

- [ ] **Stack Deployed:** Check CloudFormation stack status
- [ ] **Step Functions Graph:** View execution graph with all services
- [ ] **DynamoDB Integration:** MarkJobStarted task visible in graph
- [ ] **SNS Integration:** NotifySuccess task visible in graph
- [ ] **S3 Integration:** StoreProcessingMetadata task visible in graph
- [ ] **Lambda Functions:** All 7 functions deployed and working
- [ ] **SNS Email:** Success notification received
- [ ] **S3 Output:** Manifest and metadata files created
- [ ] **DynamoDB Records:** Job records created and updated
- [ ] **CloudWatch Metrics:** Metrics being emitted
- [ ] **API Gateway:** Endpoints working (if deployed)
- [ ] **Frontend:** Working and accessible (if deployed)

## Step 8: Troubleshooting

### Step Functions Execution Fails

1. **Check Execution Details:**
   ```powershell
   python scripts/check_execution_error.py
   ```

2. **Check CloudWatch Logs:**
   - AWS Console → CloudWatch → Log Groups
   - Check Lambda function logs
   - Check Step Functions logs

3. **Common Issues:**
   - JSONPath errors: Check input/output structure
   - Permission errors: Check IAM roles
   - Timeout errors: Check Lambda timeout settings

### SNS Email Not Received

1. **Check Subscription Status:**
   - AWS Console → SNS → Subscriptions
   - Verify subscription is "Confirmed"

2. **Check Spam Folder:**
   - SNS emails sometimes go to spam

3. **Resubscribe:**
   - Unsubscribe and resubscribe
   - Check email for confirmation link

### API Gateway Not Found

1. **Check Stack Outputs:**
   ```powershell
   python scripts/run_and_test.py
   ```

2. **Check API Gateway Console:**
   - AWS Console → API Gateway
   - Look for "SGAF Geospatial API"

3. **Redeploy if Needed:**
   ```powershell
   npx --yes aws-cdk@2 deploy --require-approval never
   ```

## Step 9: Run Program Again

### Quick Run

```powershell
# 1. Set environment variables
$env:AWS_ACCESS_KEY_ID="REPLACE_WITH_AWS_ACCESS_KEY_ID"
$env:AWS_SECRET_ACCESS_KEY="JQ9emra8+usA6ZoYgHUAs9sKhijLyKRRTL9P9hq2"
$env:AWS_DEFAULT_REGION="us-east-1"

# 2. Run test script
python scripts/run_and_test.py

# 3. Check Step Functions graph in AWS Console
# 4. Check email for SNS notification
# 5. Check S3 and DynamoDB for results
```

### Detailed Run

1. **Upload File:**
   - Use test script or API
   - File: `sample/demo.geojson`

2. **Monitor Execution:**
   - Check Step Functions console
   - View execution graph
   - Wait for completion

3. **Verify Results:**
   - Check S3 output bucket
   - Check DynamoDB table
   - Check email notification

4. **View Metrics:**
   - Check CloudWatch dashboard
   - View metrics and graphs

## Step 10: View Output and State Machine

### View Step Functions Graph

1. **AWS Console:**
   - https://console.aws.amazon.com/states/
   - State machines → SgafStateMachine-*
   - Executions → Latest execution
   - View graph

2. **What to Look For:**
   - All 9 states visible
   - DynamoDB task (MarkJobStarted)
   - SNS task (NotifySuccess)
   - S3 task (StoreProcessingMetadata)
   - Lambda tasks (multiple)
   - All states green (success)

### View Results

1. **S3 Output:**
   - Manifest.json with processing results
   - Processing-metadata.json with metadata

2. **DynamoDB:**
   - Job record with status and results

3. **Email:**
   - Success notification with summary

4. **CloudWatch:**
   - Metrics and graphs
   - Execution logs

## Summary

### Services Deployed (12+)

1. S3 - Input/Output buckets
2. DynamoDB - Job metadata
3. Lambda - 7 functions
4. Step Functions - State machine
5. API Gateway - REST API
6. SNS - Email notifications
7. EventBridge - Event monitoring
8. CloudWatch - Metrics and logs
9. Systems Manager - Parameter Store
10. SQS - Dead Letter Queue
11. X-Ray - Distributed tracing
12. IAM - Permissions
13. CloudFormation - Infrastructure

### Step Functions Graph Shows

- ✅ DynamoDB - MarkJobStarted (Direct Integration)
- ✅ S3 - StoreProcessingMetadata (via Lambda)
- ✅ SNS - NotifySuccess (Direct Integration)
- ✅ Lambda - Multiple invocations
- ✅ CloudWatch - Metrics (via Lambda)

### Next Steps

1. Run test script: `python scripts/run_and_test.py`
2. View Step Functions graph in AWS Console
3. Check email for SNS notification
4. Check S3 and DynamoDB for results
5. Deploy frontend to AWS Amplify
6. Verify all functionalities

---

**Everything is ready to run! Follow the steps above to execute the complete program! 🚀**

