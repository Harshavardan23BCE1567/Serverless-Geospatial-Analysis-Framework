# SGAF Functionality Checking Guide

Complete guide to verify all functionalities after deployment.

## Services Deployed (10+ Services)

1. **S3** - Input and Output buckets
2. **DynamoDB** - Job metadata storage
3. **Lambda** - 6 functions (API, Ingest, Process, Aggregate, UpdateStatus, Metrics)
4. **Step Functions** - Workflow orchestration
5. **API Gateway** - REST API
6. **SNS** - Email notifications
7. **EventBridge** - Event monitoring
8. **CloudWatch** - Metrics, alarms, dashboard
9. **IAM** - Permissions and roles
10. **CloudFormation** - Infrastructure as code

## Step Functions Graph - Services Visible

The state machine graph shows these services:

1. **EmitStartMetric** - Lambda (CloudWatch Metrics)
2. **MarkJobStarted** - DynamoDB (Direct integration)
3. **StoreProcessingMetadata** - S3 (Direct integration)
4. **MapProcess** - Map State
   - **ProcessItem** - Lambda (x3 parallel tasks)
5. **AggregateResults** - Lambda
6. **UpdateDynamoDB** - Lambda
7. **NotifySuccess** - SNS (Direct integration)
8. **EmitCompleteMetric** - Lambda (CloudWatch Metrics)

**Total: 8+ service integrations visible in the graph**

## How to Check Each Functionality

### 1. Check Step Functions State Machine Graph

**Steps:**
1. Go to AWS Console → Step Functions
2. Click on "State machines"
3. Find "SgafStateMachine-*"
4. Click on the state machine
5. Click "Start execution"
6. Upload a file via frontend or API to trigger execution
7. Click on the execution to view the graph

**What to Verify:**
- ✅ Graph shows all 8+ states
- ✅ DynamoDB task (MarkJobStarted) is visible
- ✅ S3 task (StoreProcessingMetadata) is visible
- ✅ Lambda tasks are visible
- ✅ SNS task (NotifySuccess) is visible
- ✅ All states show green (success)
- ✅ Execution completes successfully

**Expected Graph Flow:**
```
EmitStartMetric (Lambda)
    ↓
MarkJobStarted (DynamoDB) ← SERVICE VISIBLE
    ↓
StoreProcessingMetadata (S3) ← SERVICE VISIBLE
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
NotifySuccess (SNS) ← SERVICE VISIBLE
    ↓
EmitCompleteMetric (Lambda)
```

### 2. Check SNS Email Notifications

**Steps:**
1. Upload a file via frontend or API
2. Wait for processing to complete
3. Check your email inbox (harshavardan.n2023@vitstudent.ac.in)
4. Look for email from AWS SNS

**What to Verify:**
- ✅ Success email is received
- ✅ Email subject: "SGAF Success: {datasetId}"
- ✅ Email contains job summary
- ✅ Dataset ID, status, and results are included

**If email not received:**
1. Check AWS Console → SNS → Subscriptions
2. Verify email subscription is confirmed
3. Check spam folder
4. Verify email address is correct in stack

### 3. Check Frontend (AWS Amplify)

**Steps:**
1. Get frontend URL from AWS Amplify Console
2. Open URL in browser
3. Test file upload
4. Check status updates
5. View results

**What to Verify:**
- ✅ Frontend loads without errors
- ✅ File upload works
- ✅ Status updates in real-time
- ✅ Results are displayed correctly
- ✅ Job history is shown
- ✅ No console errors in browser

**Frontend URL:**
- Check AWS Amplify Console for the deployed app URL
- Or check S3 static website URL if deployed to S3

### 4. Check API Gateway Endpoints

**Steps:**
1. Get API Gateway URL from stack outputs
2. Test each endpoint:

**POST /upload**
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

**GET /status/{datasetId}**
```powershell
$datasetId = "YOUR_DATASET_ID"
Invoke-RestMethod -Uri "$apiUrl/status/$datasetId" -Method GET
```

**GET /jobs**
```powershell
Invoke-RestMethod -Uri "$apiUrl/jobs" -Method GET
```

**What to Verify:**
- ✅ All endpoints return 200 status
- ✅ Upload endpoint creates job
- ✅ Status endpoint returns job status
- ✅ Jobs endpoint returns job list
- ✅ CORS headers are present

### 5. Check DynamoDB Table

**Steps:**
1. Go to AWS Console → DynamoDB → Tables
2. Click on "JobsTable-*"
3. Click "Explore table items"
4. View job records

**What to Verify:**
- ✅ Jobs are created with datasetId
- ✅ Status field is updated (PENDING → PROCESSING → COMPLETED)
- ✅ Results are stored in result field
- ✅ Timestamps are set (createdAt, updatedAt)

### 6. Check S3 Buckets

**Steps:**
1. Go to AWS Console → S3
2. Check input bucket for uploaded files
3. Check output bucket for results

**Input Bucket:**
- ✅ Files are uploaded to `ingest/{datasetId}/` prefix
- ✅ Files are accessible

**Output Bucket:**
- ✅ `{datasetId}/manifest.json` exists
- ✅ `{datasetId}/processing-metadata.json` exists (from Step Functions S3 task)
- ✅ Manifest contains results

### 7. Check CloudWatch Dashboard

**Steps:**
1. Go to AWS Console → CloudWatch → Dashboards
2. Open "SGAF-Monitoring"
3. View all widgets

**What to Verify:**
- ✅ Files Ingested metric shows data
- ✅ Files Processed metric shows data
- ✅ Jobs Completed metric shows data
- ✅ Processing Metrics graph shows trends
- ✅ Error metrics are zero (or appropriate)
- ✅ Step Functions metrics show executions

### 8. Check CloudWatch Metrics

**Steps:**
1. Go to AWS Console → CloudWatch → Metrics
2. Browse custom metrics
3. Check SGAF namespaces

**Namespaces to Check:**
- `SGAF/Ingestion` - FilesIngested
- `SGAF/Processing` - FilesProcessed, ProcessingStarted, ProcessingCompleted
- `SGAF/Aggregation` - JobsCompleted
- `SGAF/Errors` - ProcessingErrors, IngestionErrors
- `AWS/States` - ExecutionsStarted, ExecutionsSucceeded, ExecutionsFailed

**What to Verify:**
- ✅ All metrics are being emitted
- ✅ Metric values increase after processing
- ✅ No unexpected errors

### 9. Check Lambda Functions

**Steps:**
1. Go to AWS Console → Lambda → Functions
2. Check each function:
   - ApiFn
   - IngestFn
   - ProcessFn
   - AggregateFn
   - UpdateStatusFn
   - MetricsFn

**What to Verify:**
- ✅ All functions are deployed
- ✅ Functions have correct environment variables
- ✅ Functions have correct permissions
- ✅ CloudWatch logs are being generated
- ✅ No errors in recent invocations

### 10. Check EventBridge Rules

**Steps:**
1. Go to AWS Console → EventBridge → Rules
2. Find "SgafStack-*StepFunctionsEventRule*"
3. Check rule configuration

**What to Verify:**
- ✅ Rule is enabled
- ✅ Event pattern matches Step Functions failures
- ✅ Target is SNS Failure Topic
- ✅ Rule triggers on failures (test if needed)

### 11. Check S3 Processing Metadata

**Steps:**
1. Go to AWS Console → S3 → Output Bucket
2. Navigate to `{datasetId}/processing-metadata.json`
3. Download and view file

**What to Verify:**
- ✅ File exists (created by Step Functions S3 task)
- ✅ Contains datasetId and numTiles
- ✅ File is created before processing starts

### 12. Check DynamoDB Job Status Updates

**Steps:**
1. Upload a file
2. Monitor DynamoDB table in real-time
3. Check status field changes

**What to Verify:**
- ✅ Status changes: PENDING → PROCESSING → COMPLETED
- ✅ MarkJobStarted task updates status to PROCESSING
- ✅ UpdateDynamoDB task updates status to COMPLETED
- ✅ Results are stored in result field

## Complete Test Workflow

### Step 1: Upload File via Frontend

1. Open frontend URL
2. Upload `sample/demo.geojson`
3. Note the dataset ID
4. Wait for processing to complete

### Step 2: Verify Step Functions Execution

1. Go to Step Functions console
2. Find the execution for your dataset ID
3. View the execution graph
4. Verify all services are visible
5. Check execution is successful

### Step 3: Verify Results

1. Check DynamoDB for job record
2. Check S3 for manifest.json
3. Check S3 for processing-metadata.json
4. Check email for notification
5. Check CloudWatch dashboard for metrics

### Step 4: Verify Frontend

1. Refresh frontend page
2. Check job status is COMPLETED
3. View results in frontend
4. Check job history list

## Troubleshooting

### Step Functions Execution Fails

1. Check CloudWatch logs for Lambda functions
2. Check Step Functions execution history
3. Verify all permissions are correct
4. Check error messages in execution graph

### SNS Email Not Received

1. Check SNS subscription status
2. Verify email address is correct
3. Check spam folder
4. Check SNS topic configuration

### Frontend Not Working

1. Check API Gateway URL is correct
2. Check CORS settings
3. Check browser console for errors
4. Verify API endpoints are accessible

### Metrics Not Showing

1. Wait 1-2 minutes for metrics to appear
2. Check CloudWatch metrics namespace
3. Verify metrics are being emitted from Lambda
4. Check metric dimensions

## Success Criteria

All functionalities are working if:

- ✅ Step Functions graph shows all 8+ service integrations
- ✅ SNS email is received
- ✅ Frontend works flawlessly
- ✅ API endpoints return correct responses
- ✅ DynamoDB records are created and updated
- ✅ S3 files are created (manifest and metadata)
- ✅ CloudWatch metrics are being emitted
- ✅ All services are within free tier limits

## Quick Verification Script

Run the test script to verify all functionalities:

```powershell
.\scripts\test.ps1
```

This script will:
1. Upload a test file
2. Wait for processing
3. Check status
4. Verify results
5. Display output

---

**Deployment Date**: ___________
**Verified By**: ___________
**All Functionalities Working**: ✅ / ❌

