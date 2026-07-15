# 🚀 START HERE - How to Run SGAF Program

## ✅ Program Status

- ✅ **Stack Deployed:** All 12+ AWS services deployed
- ✅ **Workflow Running:** Step Functions executing successfully
- ✅ **Results Generated:** Manifest created successfully
- ✅ **SNS Subscriptions:** Confirmed (both emails)
- ⚠️ **SNS Notification:** Fix deployed (emails will work after deployment completes)

## 🚀 Run the Program Now (3 Steps)

### Step 1: Run Test Script

```powershell
cd "d:\Downloads\Serverless Geospatial Analysis Framework\Serverless Geospatial Analysis Framework"

# Set AWS credentials
$env:AWS_ACCESS_KEY_ID="REPLACE_WITH_AWS_ACCESS_KEY_ID"
$env:AWS_SECRET_ACCESS_KEY="JQ9emra8+usA6ZoYgHUAs9sKhijLyKRRTL9P9hq2"
$env:AWS_DEFAULT_REGION="us-east-1"

# Run test
python scripts/run_complete_test.py
```

**This will:**
- ✅ Upload test file to S3
- ✅ Trigger Step Functions workflow
- ✅ Monitor execution
- ✅ Show results
- ✅ Provide execution graph URL

### Step 2: View Step Functions Graph

**The test script will provide a URL like:**
```
https://console.aws.amazon.com/states/home?region=us-east-1#/executions/details/{execution-arn}
```

**OR manually:**
1. Go to: https://console.aws.amazon.com/states/
2. Click "State machines"
3. Find "SgafStateMachine-*"
4. Click "Executions" tab
5. Click on latest execution
6. **View the execution graph**

### Step 3: Check Results

1. **S3 Output:**
   - Bucket: `sgafstack-outputbucket7114eb27-djibnv3zsw6s`
   - File: `{dataset-id}/manifest.json`
   - Contains: Processing results

2. **SNS Email:**
   - Email: harshavardan.n2023@vitstudent.ac.in
   - Subject: "SGAF Success: Processed Dataset"
   - Check spam folder if not received

3. **DynamoDB:**
   - Table: JobsTable-*
   - Contains: Job records

## 📊 What You'll See in Step Functions Graph

The execution graph shows **9 states** with **service integrations**:

1. **EmitStartMetric** - Lambda (CloudWatch Metrics)
2. **MarkJobStarted** - **DynamoDB** (Direct Integration) ⭐
3. **StoreProcessingMetadata** - Lambda → S3 ⭐
4. **MapProcess** - Map State
   - **ProcessItem** - Lambda (x3 parallel tasks)
5. **AggregateResults** - Lambda
6. **UpdateDynamoDB** - Lambda
7. **NotifySuccess** - **SNS** (Direct Integration) ⭐
8. **EmitCompleteMetric** - Lambda (CloudWatch Metrics)

### Services Visible in Graph

- ✅ **DynamoDB** - MarkJobStarted (Direct Integration)
- ✅ **S3** - StoreProcessingMetadata (via Lambda)
- ✅ **SNS** - NotifySuccess (Direct Integration)
- ✅ **Lambda** - Multiple Lambda invocations
- ✅ **CloudWatch** - Metrics (via Lambda)

## 📧 SNS Email Notifications

### Check Your Email

1. **Email:** harshavardan.n2023@vitstudent.ac.in
2. **Subject:** "SGAF Success: Processed Dataset"
3. **Content:** Dataset ID, Points, Polygons, Area

### Current Status

- ✅ **Subscriptions Confirmed:** Both emails are confirmed
- ✅ **Email 1:** harshavardan.n2023@vitstudent.ac.in (Confirmed)
- ✅ **Email 2:** vijaybala.kg2023@vitstudent.ac.in (Confirmed)

### If Email Not Received

1. **Check spam folder**
2. **Wait for deployment to complete** (SNS fix in progress)
3. **Verify subscription:** AWS Console → SNS → Subscriptions

## 📁 View Output Files

### S3 Output

**Manifest File:**
- Path: `s3://sgafstack-outputbucket7114eb27-djibnv3zsw6s/{dataset-id}/manifest.json`
- Contains: Processing results (pointCount, polygonCount, area, etc.)

**View in AWS Console:**
1. Go to: AWS Console → S3
2. Find bucket: `sgafstack-outputbucket7114eb27-djibnv3zsw6s`
3. Navigate to: `{dataset-id}/`
4. Download: `manifest.json`

## 🎯 Complete Workflow

### Run Program

```powershell
python scripts/run_complete_test.py
```

### View Graph

1. Use URL from test output, OR
2. AWS Console → Step Functions → View execution graph

### Check Results

1. S3 output bucket
2. DynamoDB table
3. Email notification
4. CloudWatch dashboard

## 🔍 Detailed Steps

### 1. Run Test

```powershell
python scripts/run_complete_test.py
```

### 2. View Step Functions Graph

**URL from test output:**
```
https://console.aws.amazon.com/states/home?region=us-east-1#/executions/details/{execution-arn}
```

**What to Look For:**
- All 9 states visible
- DynamoDB task (MarkJobStarted)
- SNS task (NotifySuccess)
- S3 task (StoreProcessingMetadata)
- Lambda tasks (multiple)
- All services visible

### 3. Check SNS Email

- Check: harshavardan.n2023@vitstudent.ac.in
- Look for: "SGAF Success: Processed Dataset"
- Check spam folder

### 4. Check S3 Output

- Bucket: `sgafstack-outputbucket7114eb27-djibnv3zsw6s`
- File: `{dataset-id}/manifest.json`
- Contains: Processing results

### 5. Check DynamoDB

- Table: JobsTable-*
- Record: Job status and results

## 📊 Services Deployed (12+)

1. ✅ S3 - Input/Output buckets
2. ✅ DynamoDB - Job metadata (Direct Integration)
3. ✅ Lambda - 7 functions
4. ✅ Step Functions - State machine
5. ✅ API Gateway - REST API
6. ✅ SNS - Email notifications (Direct Integration)
7. ✅ EventBridge - Event monitoring
8. ✅ CloudWatch - Metrics and logs
9. ✅ Systems Manager - Parameter Store
10. ✅ SQS - Dead Letter Queue
11. ✅ X-Ray - Distributed tracing
12. ✅ IAM - Permissions
13. ✅ CloudFormation - Infrastructure

## 🎉 Summary

### What's Working

- ✅ Stack deployed successfully
- ✅ Step Functions workflow running
- ✅ Manifest created successfully
- ✅ SNS subscriptions confirmed
- ✅ Results generated correctly
- ✅ Services visible in graph

### How to Run Again

```powershell
# Run test
python scripts/run_complete_test.py

# View graph
# Use URL from test output or AWS Console

# Check results
# S3, DynamoDB, Email, CloudWatch
```

## 📚 Documentation

- **START_HERE.md** - This file (quick start)
- **RUN_PROGRAM_COMPLETE.md** - Complete guide
- **HOW_TO_RUN_AND_VIEW_OUTPUT.md** - Detailed steps
- **QUICK_RUN_GUIDE.md** - Quick reference

## 🚀 Ready to Run!

**Run the program:**
```powershell
python scripts/run_complete_test.py
```

**View Step Functions graph:**
- Use URL from test output
- Or: AWS Console → Step Functions → View execution graph

**Check results:**
- S3 output bucket
- DynamoDB table
- Email notification
- CloudWatch dashboard

---

**Everything is ready! Run the program and view the Step Functions graph to see all services! 🎉**

