# How to Check All Functionalities - Complete Guide

After deployment, follow this guide to verify all services are working correctly.

## Prerequisites

- AWS Console access
- Email access (harshavardan.n2023@vitstudent.ac.in)
- Sample GeoJSON file (sample/demo.geojson)

## Quick Check List

- [ ] Step Functions graph shows all services
- [ ] SNS email is received
- [ ] Frontend works (when deployed)
- [ ] API endpoints work
- [ ] DynamoDB records are created
- [ ] S3 files are created
- [ ] CloudWatch metrics are showing
- [ ] All 12+ services are deployed

## 1. Check Step Functions Graph (MOST IMPORTANT)

### Steps:
1. Go to AWS Console → Step Functions
2. Click on "State machines"
3. Find "SgafStateMachine-*"
4. Click on the state machine
5. **Upload a file first** (via API or frontend)
6. Click on "Executions" tab
7. Click on the latest execution
8. View the execution graph

### What to Verify:
✅ **Graph shows all 9 states:**
1. EmitStartMetric (Lambda)
2. MarkJobStarted (DynamoDB) ⭐ - **DIRECT INTEGRATION VISIBLE**
3. StoreProcessingMetadata (Lambda → S3) ⭐
4. MapProcess (Map state)
   - ProcessItem (Lambda) - Tile 0
   - ProcessItem (Lambda) - Tile 1
   - ProcessItem (Lambda) - Tile 2
5. AggregateResults (Lambda)
6. UpdateDynamoDB (Lambda)
7. NotifySuccess (SNS) ⭐ - **DIRECT INTEGRATION VISIBLE**
8. EmitCompleteMetric (Lambda)

✅ All states show **green** (success)
✅ Execution completes successfully
✅ **DynamoDB task is visible** in the graph
✅ **SNS task is visible** in the graph

### Expected Graph Flow:
```
EmitStartMetric (Lambda)
    ↓
MarkJobStarted (DynamoDB) ← SERVICE VISIBLE IN GRAPH ⭐
    ↓
StoreProcessingMetadata (Lambda) ← S3 INTEGRATION ⭐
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
NotifySuccess (SNS) ← SERVICE VISIBLE IN GRAPH ⭐
    ↓
EmitCompleteMetric (Lambda)
```

## 2. Check SNS Email Notifications

### Steps:
1. **Confirm SNS subscription first:**
   - Go to AWS Console → SNS → Subscriptions
   - Verify email subscriptions are confirmed
   - If not confirmed, check your email and click confirmation link

2. **Upload a file** via API or frontend
3. **Wait for processing** to complete (30-60 seconds)
4. **Check email inbox**: harshavardan.n2023@vitstudent.ac.in
5. **Look for email** from AWS SNS

### What to Verify:
✅ Success email is received
✅ Email subject: "SGAF Success: {datasetId}"
✅ Email contains:
   - Dataset ID
   - Status: ok
   - Point count, polygon count
   - Polygon area
   - Manifest key

### If email not received:
1. Check spam folder
2. Verify SNS subscription is confirmed
3. Check SNS topic in AWS Console
4. Verify email address is correct

## 3. Check API Gateway Endpoints

### Get API Gateway URL:
```powershell
# Get API URL from stack outputs
aws cloudformation describe-stacks --stack-name SgafStack --query "Stacks[0].Outputs[?OutputKey=='ApiGatewayUrl'].OutputValue" --output text
```

### Test POST /upload:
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

### Test GET /status/{datasetId}:
```powershell
$datasetId = "YOUR_DATASET_ID"
Invoke-RestMethod -Uri "$apiUrl/status/$datasetId" -Method GET
```

### Test GET /jobs:
```powershell
Invoke-RestMethod -Uri "$apiUrl/jobs" -Method GET
```

### What to Verify:
✅ All endpoints return 200 status
✅ Upload endpoint creates job
✅ Status endpoint returns job status
✅ Jobs endpoint returns job list
✅ CORS headers are present

## 4. Check DynamoDB Table

### Steps:
1. Go to AWS Console → DynamoDB → Tables
2. Click on "JobsTable-*"
3. Click "Explore table items"
4. View job records

### What to Verify:
✅ Jobs are created with datasetId
✅ Status field is updated:
   - PENDING (initial)
   - PROCESSING (after MarkJobStarted task)
   - COMPLETED (after UpdateDynamoDB task)
✅ Results are stored in result field
✅ Timestamps are set (createdAt, updatedAt)

## 5. Check S3 Buckets

### Input Bucket:
1. Go to AWS Console → S3
2. Find input bucket (from stack outputs)
3. Check `ingest/{datasetId}/` prefix
4. Verify uploaded files are present

### Output Bucket:
1. Go to AWS Console → S3
2. Find output bucket (from stack outputs)
3. Check `{datasetId}/` prefix
4. Verify files:
   - ✅ `manifest.json` - Processing results
   - ✅ `processing-metadata.json` - Metadata from Step Functions

### What to Verify:
✅ Files are uploaded to input bucket
✅ `manifest.json` exists in output bucket
✅ `processing-metadata.json` exists (from StoreProcessingMetadata task)
✅ Manifest contains results (pointCount, polygonCount, etc.)

## 6. Check CloudWatch Dashboard

### Steps:
1. Go to AWS Console → CloudWatch → Dashboards
2. Open "SGAF-Monitoring"
3. View all widgets

### What to Verify:
✅ **Files Ingested** metric shows data
✅ **Files Processed** metric shows data
✅ **Jobs Completed** metric shows data
✅ **Processing Metrics Over Time** graph shows trends
✅ **Error Metrics** are zero (or appropriate)
✅ **Step Functions Execution Metrics** show executions
✅ All widgets are visible and populated

## 7. Check CloudWatch Metrics

### Steps:
1. Go to AWS Console → CloudWatch → Metrics
2. Browse custom metrics
3. Check SGAF namespaces

### Namespaces to Check:
- `SGAF/Ingestion` - FilesIngested
- `SGAF/Processing` - FilesProcessed, ProcessingStarted, ProcessingCompleted
- `SGAF/Aggregation` - JobsCompleted
- `SGAF/Errors` - ProcessingErrors, IngestionErrors
- `AWS/States` - ExecutionsStarted, ExecutionsSucceeded, ExecutionsFailed

### What to Verify:
✅ All metrics are being emitted
✅ Metric values increase after processing
✅ No unexpected errors

## 8. Check Lambda Functions

### Steps:
1. Go to AWS Console → Lambda → Functions
2. Check each function:
   - ApiFn
   - IngestFn
   - ProcessFn
   - AggregateFn
   - UpdateStatusFn
   - MetricsFn
   - StoreMetadataFn

### What to Verify:
✅ All 7 functions are deployed
✅ Functions have correct environment variables
✅ Functions have correct permissions
✅ CloudWatch logs are being generated
✅ No errors in recent invocations
✅ X-Ray tracing is enabled (check Configuration → Monitoring and observability tools)

## 9. Check X-Ray Tracing

### Steps:
1. Go to AWS Console → X-Ray → Service map
2. View service map
3. Check traces

### What to Verify:
✅ Service map shows all services
✅ Traces are being generated
✅ Lambda functions are traced
✅ Step Functions is traced

## 10. Check Systems Manager Parameter Store

### Steps:
1. Go to AWS Console → Systems Manager → Parameter Store
2. Find parameter: `/sgaf/config`
3. View parameter value

### What to Verify:
✅ Parameter exists
✅ Contains configuration (max_file_size, max_items, region)
✅ Lambda functions can read it

## 11. Check SQS Dead Letter Queue

### Steps:
1. Go to AWS Console → SQS → Queues
2. Find queue: `sgaf-processing-dlq`
3. View queue details

### What to Verify:
✅ Queue exists
✅ Queue is configured (14-day retention)
✅ Queue is empty (no failed messages)

## 12. Check EventBridge Rules

### Steps:
1. Go to AWS Console → EventBridge → Rules
2. Find rule: `SgafStack-*StepFunctionsEventRule*`
3. Check rule configuration

### What to Verify:
✅ Rule is enabled
✅ Event pattern matches Step Functions failures
✅ Target is SNS Failure Topic

## 13. Test Complete Workflow

### Step-by-Step Test:

1. **Upload file via API:**
   ```powershell
   .\scripts\test.ps1
   ```

2. **Monitor Step Functions:**
   - Go to Step Functions console
   - Watch execution in real-time
   - Verify all states execute

3. **Check DynamoDB:**
   - Verify job record is created
   - Check status updates

4. **Check S3:**
   - Verify manifest.json is created
   - Verify processing-metadata.json is created

5. **Check Email:**
   - Verify success notification is received

6. **Check CloudWatch:**
   - Verify metrics are updated
   - Check dashboard widgets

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

## Troubleshooting

### Step Functions Execution Fails:
1. Check CloudWatch logs for Lambda functions
2. Check Step Functions execution history
3. Verify all permissions are correct
4. Check error messages in execution graph

### SNS Email Not Received:
1. Check SNS subscription status
2. Verify email address is correct
3. Check spam folder
4. Check SNS topic configuration

### API Gateway Returns 500:
1. Check Lambda function logs
2. Verify API Gateway integration
3. Check CORS settings

### Metrics Not Showing:
1. Wait 1-2 minutes for metrics to appear
2. Check CloudWatch metrics namespace
3. Verify metrics are being emitted from Lambda

## Success Criteria

All functionalities are working if:

✅ Step Functions graph shows all 9 states
✅ **DynamoDB task is visible** in graph ⭐
✅ **SNS task is visible** in graph ⭐
✅ SNS email is received
✅ API endpoints return correct responses
✅ DynamoDB records are created and updated
✅ S3 files are created (manifest and metadata)
✅ CloudWatch metrics are being emitted
✅ All 12+ services are deployed and working
✅ All services are within free tier limits

---

**Follow this guide to verify all functionalities are working correctly! 🚀**

