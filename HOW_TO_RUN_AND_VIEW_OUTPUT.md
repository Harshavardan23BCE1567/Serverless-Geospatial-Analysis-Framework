# 🚀 How to Run SGAF Program and View Output

## Quick Start - Run the Program

### Step 1: Run Test Script

```powershell
cd "d:\Downloads\Serverless Geospatial Analysis Framework\Serverless Geospatial Analysis Framework"

# Set AWS credentials
$env:AWS_ACCESS_KEY_ID="REPLACE_WITH_AWS_ACCESS_KEY_ID"
$env:AWS_SECRET_ACCESS_KEY="JQ9emra8+usA6ZoYgHUAs9sKhijLyKRRTL9P9hq2"
$env:AWS_DEFAULT_REGION="us-east-1"

# Run test
python scripts/run_and_test.py
```

**This will:**
- ✅ Check stack status
- ✅ Verify SNS subscriptions
- ✅ Upload test file to S3
- ✅ Trigger Step Functions workflow
- ✅ Monitor execution
- ✅ Show results

## Step 2: View Step Functions State Machine Graph

### Method 1: AWS Console (Best Way)

1. **Open AWS Console:**
   - Go to: https://console.aws.amazon.com/states/
   - Or: AWS Console → Step Functions

2. **Find State Machine:**
   - Click on "State machines" (left sidebar)
   - Find "SgafStateMachine-*" 
   - Click on it

3. **View Executions:**
   - Click on "Executions" tab
   - You'll see a list of executions
   - Click on the **latest execution** (most recent)

4. **View Graph:**
   - You'll see the **execution graph**
   - This shows all the states and services
   - **Green** = Success, **Red** = Failed

### What You'll See in the Graph

The graph shows these **services and states**:

1. **EmitStartMetric** - Lambda (CloudWatch Metrics)
2. **MarkJobStarted** - **DynamoDB** (Direct Integration) ⭐
   - This is a **direct DynamoDB integration** visible in the graph
3. **StoreProcessingMetadata** - Lambda → S3 ⭐
   - This shows **S3 integration** via Lambda
4. **MapProcess** - Map State
   - Contains **3 parallel ProcessItem tasks**
   - Each processes a tile
5. **AggregateResults** - Lambda
   - Combines results from all tiles
6. **UpdateDynamoDB** - Lambda
   - Updates job status in DynamoDB
7. **NotifySuccess** - **SNS** (Direct Integration) ⭐
   - This is a **direct SNS integration** visible in the graph
8. **EmitCompleteMetric** - Lambda (CloudWatch Metrics)

### Services Visible in Graph

- ✅ **DynamoDB** - MarkJobStarted (Direct Integration)
- ✅ **S3** - StoreProcessingMetadata (via Lambda)
- ✅ **SNS** - NotifySuccess (Direct Integration)
- ✅ **Lambda** - Multiple Lambda invocations
- ✅ **CloudWatch** - Metrics (via Lambda)

## Step 3: Check SNS Email

### Check Your Email

1. **Email Address:**
   - harshavardan.n2023@vitstudent.ac.in

2. **What to Look For:**
   - Subject: "SGAF Success: Processed Dataset"
   - From: AWS SNS
   - Contains: Dataset ID, Points, Polygons, Area

3. **If Not Received:**
   - Check **spam folder**
   - Check AWS Console → SNS → Subscriptions
   - Verify subscription is "Confirmed"

### Current Status

- ✅ **SNS Subscriptions:** Confirmed
- ✅ **Both emails subscribed:** harshavardan.n2023@vitstudent.ac.in and vijaybala.kg2023@vitstudent.ac.in
- ✅ **Emails should be received** after processing completes

## Step 4: View Output Files

### S3 Output

1. **Go to AWS Console:**
   - AWS Console → S3
   - Find bucket: `sgafstack-outputbucket-*`

2. **Navigate to Results:**
   - Click on the bucket
   - Find folder with your dataset ID (e.g., `test-1762687703`)
   - Click on it

3. **View Files:**
   - **manifest.json** - Processing results
   - **processing-metadata.json** - Metadata

4. **Download manifest.json:**
   - Click on `manifest.json`
   - Click "Download"
   - Open in text editor to view results

### Manifest.json Contents

```json
{
  "datasetId": "test-1762687703",
  "ok": true,
  "tiles": [
    {
      "tile": 0,
      "status": "ok",
      "pointCount": 1,
      "polygonCount": 0,
      "polygonAreaSum": 0.0,
      "otherCount": 0
    },
    {
      "tile": 1,
      "status": "ok",
      "pointCount": 1,
      "polygonCount": 0,
      "polygonAreaSum": 0.0,
      "otherCount": 0
    },
    {
      "tile": 2,
      "status": "ok",
      "pointCount": 1,
      "polygonCount": 0,
      "polygonAreaSum": 0.0,
      "otherCount": 0
    }
  ],
  "bbox": [0.0, 0.0, 0.002, 0.001],
  "pointCount": 3,
  "pointCentroid": [0.001, 0.0003333333333333333],
  "polygonCount": 0,
  "polygonArea": 0.0,
  "otherCount": 0
}
```

### Using Script to View Output

```powershell
python scripts/run_and_test.py
```

This automatically downloads and displays the manifest.

## Step 5: Check DynamoDB

### View Job Records

1. **Go to AWS Console:**
   - AWS Console → DynamoDB → Tables
   - Find "JobsTable-*"
   - Click on it

2. **View Items:**
   - Click "Explore table items"
   - You'll see job records
   - Find your dataset ID
   - View status and results

### What You'll See

- **datasetId:** Your test dataset ID
- **status:** COMPLETED
- **fileName:** demo.geojson
- **result:** Processing results
- **createdAt:** Timestamp
- **updatedAt:** Timestamp

## Step 6: Check CloudWatch Dashboard

### View Metrics

1. **Go to AWS Console:**
   - AWS Console → CloudWatch → Dashboards
   - Find "SGAF-Monitoring"
   - Click on it

2. **View Widgets:**
   - Files Ingested
   - Files Processed
   - Jobs Completed
   - Processing Metrics Over Time
   - Error Metrics
   - Step Functions Execution Metrics

## Complete Workflow Example

### Run Complete Test

```powershell
# 1. Set credentials
$env:AWS_ACCESS_KEY_ID="REPLACE_WITH_AWS_ACCESS_KEY_ID"
$env:AWS_SECRET_ACCESS_KEY="JQ9emra8+usA6ZoYgHUAs9sKhijLyKRRTL9P9hq2"
$env:AWS_DEFAULT_REGION="us-east-1"

# 2. Run test
python scripts/run_and_test.py

# Output will show:
# - Stack status
# - SNS subscriptions
# - File upload
# - Execution status
# - Results in S3
# - Manifest contents
```

### View Step Functions Graph

1. **AWS Console:**
   - https://console.aws.amazon.com/states/
   - State machines → SgafStateMachine-*
   - Executions → Latest execution
   - **View graph**

2. **What to Look For:**
   - All 9 states visible
   - DynamoDB task (MarkJobStarted)
   - SNS task (NotifySuccess)
   - S3 task (StoreProcessingMetadata)
   - Lambda tasks (multiple)
   - All states green (success)

### Check Results

1. **S3:**
   - Bucket: `sgafstack-outputbucket-*`
   - File: `{dataset-id}/manifest.json`
   - Contains: Processing results

2. **DynamoDB:**
   - Table: `JobsTable-*`
   - Record: Job status and results

3. **Email:**
   - Inbox: harshavardan.n2023@vitstudent.ac.in
   - Subject: "SGAF Success: Processed Dataset"
   - Contains: Dataset summary

## Troubleshooting

### Step Functions Execution Shows Some States Missing

**This is normal if:**
- The execution started from the middle (S3 trigger)
- Some states execute very quickly
- The graph shows the main processing flow

**To see all states:**
- Check the execution history
- Look at the event timeline
- All states should be in the history

### SNS Email Not Received

**Check:**
1. Spam folder
2. AWS Console → SNS → Subscriptions
3. Verify subscription is "Confirmed"

**Current Status:**
- ✅ Subscriptions are **Confirmed**
- ✅ Emails should be received

### Execution Fails

**Check Error:**
```powershell
python scripts/check_execution_error.py
```

**Common Issues:**
- JSONPath errors: Usually fixed in deployment
- Permission errors: Check IAM roles
- The latest deployment should fix SNS notification issues

## Summary

### What's Working

- ✅ Stack deployed successfully
- ✅ Step Functions workflow running
- ✅ Manifest created successfully
- ✅ SNS subscriptions confirmed
- ✅ Results generated correctly
- ✅ All services visible in graph

### How to Run Again

```powershell
# Run test
python scripts/run_and_test.py

# View graph
# AWS Console → Step Functions → View execution graph

# Check results
# S3 output bucket
# DynamoDB table
# Email notification
```

### Services in Graph

- ✅ DynamoDB - MarkJobStarted (Direct Integration)
- ✅ S3 - StoreProcessingMetadata (via Lambda)
- ✅ SNS - NotifySuccess (Direct Integration)
- ✅ Lambda - Multiple invocations
- ✅ CloudWatch - Metrics (via Lambda)

---

## 🎉 Ready to Run!

**Run the program:**
```powershell
python scripts/run_and_test.py
```

**View Step Functions graph:**
- AWS Console → Step Functions → View execution graph

**Check results:**
- S3 output bucket
- DynamoDB table
- Email notification

**All services are working! 🚀**

