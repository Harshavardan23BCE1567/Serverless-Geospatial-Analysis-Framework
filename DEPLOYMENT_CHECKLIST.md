# SGAF Deployment and Testing Checklist

This checklist helps you verify that all services are properly deployed and functioning.

## Prerequisites

- [ ] AWS Account with Free Tier eligibility
- [ ] AWS CLI installed and configured (`aws configure`)
- [ ] Python 3.12+ installed
- [ ] Node.js 18+ installed
- [ ] CDK installed (`npm install -g aws-cdk`) or use npx
- [ ] PowerShell (Windows) or Bash (Linux/Mac)

## Pre-Deployment Setup

### 1. Configure AWS Credentials

```powershell
# Windows PowerShell
aws configure
# Enter your AWS Access Key ID
# Enter your AWS Secret Access Key
# Enter default region (e.g., us-east-1)
# Enter default output format (json)
```

### 2. Update Email in Stack

- [ ] Open `sgaf/stack.py`
- [ ] Update email addresses in SNS subscriptions (lines ~89-94)
- [ ] Replace `harshavardan.n2023@vitstudent.ac.in` with your email

### 3. Set Environment Variables (Optional)

```powershell
$env:CDK_DEFAULT_ACCOUNT = "YOUR_AWS_ACCOUNT_ID"
$env:CDK_DEFAULT_REGION = "us-east-1"
```

## Deployment Steps

### Step 1: Deploy Infrastructure

```powershell
# Windows
cd "Serverless Geospatial Analysis Framework"
.\scripts\deploy.ps1

# Linux/Mac
./scripts/deploy.sh
```

**Checklist:**
- [ ] Deployment completes without errors
- [ ] Stack outputs are displayed
- [ ] API Gateway URL is shown
- [ ] Note down the API Gateway URL

### Step 2: Confirm SNS Email Subscription

- [ ] Check your email inbox
- [ ] Find emails from AWS SNS
- [ ] Click "Confirm subscription" links for both success and failure topics
- [ ] Verify subscription status in AWS Console → SNS → Subscriptions

### Step 3: Deploy Frontend

**Option A: AWS Amplify (Recommended)**

1. Go to AWS Amplify Console: https://console.aws.amazon.com/amplify
2. Click "New app" → "Host web app"
3. Choose "Deploy without Git provider"
4. Create a zip file of the `frontend` folder
5. Upload the zip file
6. App name: `sgaf-frontend`
7. Click "Save and deploy"

**Option B: S3 Static Website Hosting**

```powershell
.\scripts\s3-static-hosting.ps1
```

**Checklist:**
- [ ] Frontend is deployed
- [ ] Frontend URL is accessible
- [ ] API URL is updated in `frontend/app.js`

## Service Verification Checklist

### 1. S3 Buckets

- [ ] **Input Bucket**: Verify in AWS Console → S3
  - Bucket name from stack outputs
  - Block public access enabled
  - Lifecycle rule (3 days) configured
  
- [ ] **Output Bucket**: Verify in AWS Console → S3
  - Bucket name from stack outputs
  - Block public access enabled
  - Lifecycle rule (3 days) configured

### 2. DynamoDB Table

- [ ] **JobsTable**: Verify in AWS Console → DynamoDB
  - Table name from stack outputs
  - Partition key: `datasetId`
  - Billing mode: Pay-per-request
  - Table is empty (no items initially)

### 3. Lambda Functions

Verify all Lambda functions in AWS Console → Lambda:

- [ ] **ApiFn**: API Gateway handler
  - Runtime: Python 3.12
  - Memory: 128 MB
  - Timeout: 10 seconds
  - Environment variables set correctly

- [ ] **IngestFn**: S3 trigger handler
  - Runtime: Python 3.12
  - Memory: 128 MB
  - Timeout: 10 seconds
  - S3 trigger configured

- [ ] **ProcessFn**: GeoJSON/GeoTIFF processor
  - Runtime: Python 3.12
  - Memory: 128 MB
  - Timeout: 10 seconds

- [ ] **AggregateFn**: Results aggregator
  - Runtime: Python 3.12
  - Memory: 128 MB
  - Timeout: 10 seconds

- [ ] **UpdateStatusFn**: DynamoDB updater
  - Runtime: Python 3.12
  - Memory: 128 MB
  - Timeout: 10 seconds

- [ ] **MetricsFn**: CloudWatch metrics emitter
  - Runtime: Python 3.12
  - Memory: 128 MB
  - Timeout: 5 seconds

### 4. Step Functions State Machine

- [ ] **State Machine**: Verify in AWS Console → Step Functions
  - State machine name: `SgafStateMachine-*`
  - Type: Standard
  - State machine graph shows:
    - ✅ EmitStartMetric (Lambda)
    - ✅ MapProcess (Map state)
      - ProcessItem (Lambda) - inside map
    - ✅ AggregateResults (Lambda)
    - ✅ UpdateDynamoDB (Lambda)
    - ✅ NotifySuccess (SNS)
    - ✅ EmitCompleteMetric (Lambda)
  - All states have error handling (catch blocks)

### 5. API Gateway

- [ ] **REST API**: Verify in AWS Console → API Gateway
  - API name: "SGAF Geospatial API"
  - Endpoints:
    - `POST /upload` - Upload file
    - `GET /status/{datasetId}` - Get job status
    - `GET /jobs` - List all jobs
  - CORS enabled
  - API URL from stack outputs is accessible

### 6. SNS Topics

- [ ] **Success Topic**: Verify in AWS Console → SNS
  - Topic name: `SgafStack-*SgafSuccess*`
  - Email subscription confirmed
  
- [ ] **Failure Topic**: Verify in AWS Console → SNS
  - Topic name: `SgafStack-*SgafFailure*`
  - Email subscription confirmed

### 7. EventBridge Rules

- [ ] **Step Functions Failure Rule**: Verify in AWS Console → EventBridge
  - Rule name: `SgafStack-*StepFunctionsEventRule*`
  - Event pattern: Step Functions execution failures
  - Target: SNS Failure Topic
  - Rule is enabled

### 8. CloudWatch Dashboard

- [ ] **Dashboard**: Verify in AWS Console → CloudWatch → Dashboards
  - Dashboard name: "SGAF-Monitoring"
  - Widgets visible:
    - Files Ingested (single value)
    - Files Processed (single value)
    - Jobs Completed (single value)
    - Processing Metrics Over Time (graph)
    - Processing Errors Alarm (alarm widget)
    - Error Metrics (graph)
    - Step Functions Execution Metrics (graph)

### 9. CloudWatch Alarms

- [ ] **Processing Error Alarm**: Verify in AWS Console → CloudWatch → Alarms
  - Alarm name: `SgafStack-*ProcessingErrorAlarm*`
  - Metric: SGAF/Errors.ProcessingErrors
  - Threshold: 5
  - Action: SNS Failure Topic

## Functional Testing Checklist

### Test 1: File Upload via Frontend

1. Open frontend URL in browser
2. Upload `sample/demo.geojson` file
3. Verify:
   - [ ] File upload succeeds
   - [ ] Dataset ID is displayed
   - [ ] Status shows "PENDING" then "PROCESSING"

### Test 2: Step Functions Execution

1. Go to AWS Console → Step Functions
2. Find the execution for your uploaded file
3. Verify:
   - [ ] Execution starts successfully
   - [ ] All states execute in order:
     - EmitStartMetric ✅
     - MapProcess (with 3 ProcessItem tasks) ✅
     - AggregateResults ✅
     - UpdateDynamoDB ✅
     - NotifySuccess ✅
     - EmitCompleteMetric ✅
   - [ ] Execution completes successfully (green)
   - [ ] Execution graph shows all services

### Test 3: DynamoDB Status Update

1. Go to AWS Console → DynamoDB → Tables → JobsTable
2. Query/Scan for your dataset ID
3. Verify:
   - [ ] Record exists with datasetId
   - [ ] Status is "COMPLETED"
   - [ ] Result field contains summary
   - [ ] createdAt and updatedAt timestamps are set

### Test 4: S3 Output

1. Go to AWS Console → S3 → Output Bucket
2. Navigate to `{datasetId}/manifest.json`
3. Verify:
   - [ ] manifest.json exists
   - [ ] File contains:
     - `datasetId`
     - `ok: true`
     - `tiles` array with 3 items
     - `total_area` or similar metrics
     - `pointCount`, `polygonCount`, etc.

### Test 5: API Endpoints

**Test POST /upload:**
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

- [ ] Upload succeeds
- [ ] Returns datasetId and status

**Test GET /status/{datasetId}:**
```powershell
$datasetId = "YOUR_DATASET_ID"
Invoke-RestMethod -Uri "$apiUrl/status/$datasetId" -Method GET
```

- [ ] Status query succeeds
- [ ] Returns job status and result

**Test GET /jobs:**
```powershell
Invoke-RestMethod -Uri "$apiUrl/jobs" -Method GET
```

- [ ] Jobs list succeeds
- [ ] Returns array of jobs

### Test 6: CloudWatch Metrics

1. Go to AWS Console → CloudWatch → Metrics
2. Verify metrics are being emitted:
   - [ ] SGAF/Ingestion.FilesIngested
   - [ ] SGAF/Processing.FilesProcessed
   - [ ] SGAF/Processing.ProcessingStarted
   - [ ] SGAF/Processing.ProcessingCompleted
   - [ ] SGAF/Aggregation.JobsCompleted
   - [ ] AWS/States.ExecutionsStarted
   - [ ] AWS/States.ExecutionsSucceeded

### Test 7: SNS Notifications

- [ ] Check email inbox for success notification
- [ ] Email contains:
  - Subject: "SGAF Success: {datasetId}"
  - Message with job summary
  - Dataset ID and results

### Test 8: Error Handling

1. Try uploading a file larger than 1 MB
2. Verify:
   - [ ] Upload fails with appropriate error
   - [ ] Error metric is emitted
   - [ ] Failure notification is sent (if configured)

## Step Functions Graph Verification

After running a test, check the Step Functions execution graph:

**Expected Graph Structure:**
```
EmitStartMetric (Lambda)
    ↓
MapProcess (Map State)
    ├── ProcessItem (Lambda) - Tile 0
    ├── ProcessItem (Lambda) - Tile 1
    └── ProcessItem (Lambda) - Tile 2
    ↓
AggregateResults (Lambda)
    ↓
UpdateDynamoDB (Lambda)
    ↓
NotifySuccess (SNS)
    ↓
EmitCompleteMetric (Lambda)
```

**Verify:**
- [ ] All 7 states are visible in the graph
- [ ] Map state shows 3 parallel ProcessItem tasks
- [ ] All states show green (success)
- [ ] Execution time is reasonable (< 30 seconds)
- [ ] Input/Output JSON is visible for each state

## CloudWatch Dashboard Verification

1. Go to CloudWatch → Dashboards → SGAF-Monitoring
2. Verify:
   - [ ] All widgets are visible
   - [ ] Metrics show data after test execution
   - [ ] Graphs display trends
   - [ ] No errors in alarm widget
   - [ ] Step Functions metrics show executions

## Performance Verification

- [ ] File upload completes in < 5 seconds
- [ ] Step Functions execution completes in < 30 seconds
- [ ] Frontend status polling updates every 3 seconds
- [ ] API responses are < 1 second

## Free Tier Compliance

Verify all services are within free tier limits:

- [ ] S3: < 5 GB storage, < 20K GET requests
- [ ] DynamoDB: < 25 GB storage, pay-per-request
- [ ] Lambda: < 1M requests/month, < 400K GB-seconds
- [ ] Step Functions: < 4K state transitions/month
- [ ] API Gateway: < 1M API calls/month
- [ ] CloudWatch: < 10 custom metrics, < 5 GB logs
- [ ] SNS: < 1M requests/month
- [ ] EventBridge: < 1M custom events/month

## Troubleshooting

### Common Issues

1. **Deployment fails**: Check AWS credentials and permissions
2. **SNS email not received**: Check spam folder, confirm subscription
3. **Step Functions execution fails**: Check CloudWatch logs for Lambda functions
4. **API Gateway returns 500**: Check Lambda function logs
5. **Frontend can't connect**: Verify API URL is correct, check CORS settings
6. **Metrics not showing**: Wait 1-2 minutes for metrics to appear

### Check Logs

- Lambda logs: CloudWatch → Log Groups → `/aws/lambda/SgafStack-*`
- Step Functions logs: CloudWatch → Log Groups → `/aws/vendedlogs/states/SgafStack-*`
- API Gateway logs: CloudWatch → Log Groups → `/aws/apigateway/*`

## Cleanup

To destroy the stack:

```powershell
# Windows
cdk destroy

# Or use destroy script
.\scripts\destroy.sh  # Linux/Mac
```

**Note**: Empty S3 buckets before destroying stack if deletion fails.

## Success Criteria

All items in this checklist should be checked for a successful deployment:

- ✅ All 8 AWS services deployed
- ✅ Step Functions workflow shows all services
- ✅ Frontend is accessible and functional
- ✅ File upload and processing works
- ✅ CloudWatch metrics are being emitted
- ✅ SNS notifications are received
- ✅ API endpoints are working
- ✅ All services within free tier limits

## Next Steps

After successful deployment:

1. Monitor CloudWatch dashboard for metrics
2. Test with different GeoJSON files
3. Check SNS notifications for each job
4. Review Step Functions execution graphs
5. Monitor costs in AWS Cost Explorer

---

**Deployment Date**: ___________
**Deployed By**: ___________
**AWS Region**: ___________
**Stack Name**: SgafStack
**Frontend URL**: ___________
**API Gateway URL**: ___________

