# 🚀 How to Run SGAF Program - Complete Instructions

## ✅ Program Status

- ✅ **Stack Deployed:** All 12+ AWS services deployed
- ✅ **Workflow Running:** Step Functions executing successfully
- ✅ **Results Generated:** Manifest created successfully
- ✅ **SNS Subscriptions:** Confirmed (both emails)
- ✅ **Services Visible:** All services in Step Functions graph

## 🚀 Run the Program (3 Simple Steps)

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

**Output:**
- Stack status
- SNS subscriptions
- File upload
- Execution monitoring
- Results
- **Execution graph URL**

### Step 2: View Step Functions Graph

**The test script provides a URL like:**
```
https://console.aws.amazon.com/states/home?region=us-east-1#/executions/details/arn:aws:states:us-east-1:841722555450:execution:SgafStateMachineD52BB3C1-orfaGMXaGtF0:{execution-id}
```

**Copy this URL and open it in your browser!**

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

2. **SNS Email:**
   - Email: harshavardan.n2023@vitstudent.ac.in
   - Subject: "SGAF Success: Processed Dataset"

3. **DynamoDB:**
   - Table: JobsTable-*
   - Contains: Job records

## 📊 Step Functions Graph - What You'll See

### Expected Graph Structure

The execution graph shows **9 states**:

1. **EmitStartMetric** - Lambda
2. **MarkJobStarted** - **DynamoDB** (Direct Integration) ⭐
3. **StoreProcessingMetadata** - Lambda → S3 ⭐
4. **MapProcess** - Map State
   - **ProcessItem** - Lambda (x3 parallel)
5. **AggregateResults** - Lambda
6. **UpdateDynamoDB** - Lambda
7. **NotifySuccess** - **SNS** (Direct Integration) ⭐
8. **EmitCompleteMetric** - Lambda

### Services Visible

- ✅ **DynamoDB** - MarkJobStarted (Direct Integration)
- ✅ **S3** - StoreProcessingMetadata (via Lambda)
- ✅ **SNS** - NotifySuccess (Direct Integration)
- ✅ **Lambda** - Multiple Lambda invocations

## 📧 SNS Email

### Check Your Email

- **Email:** harshavardan.n2023@vitstudent.ac.in
- **Subject:** "SGAF Success: Processed Dataset"
- **Status:** Subscriptions confirmed ✅

### If Not Received

1. Check spam folder
2. Wait for deployment to complete
3. Verify subscription in AWS Console

## 📁 View Output

### S3 Output

- **Bucket:** `sgafstack-outputbucket7114eb27-djibnv3zsw6s`
- **File:** `{dataset-id}/manifest.json`
- **Contains:** Processing results

### View in AWS Console

1. AWS Console → S3
2. Find bucket: `sgafstack-outputbucket7114eb27-djibnv3zsw6s`
3. Navigate to: `{dataset-id}/`
4. Download: `manifest.json`

## 🎯 Complete Workflow

### Run Program

```powershell
python scripts/run_complete_test.py
```

### View Graph

1. Copy URL from test output
2. Open in browser
3. View execution graph
4. See all services

### Check Results

1. S3 output bucket
2. DynamoDB table
3. Email notification
4. CloudWatch dashboard

## 📊 Services Deployed (12+)

1. ✅ S3
2. ✅ DynamoDB (Direct Integration)
3. ✅ Lambda (7 functions)
4. ✅ Step Functions
5. ✅ API Gateway
6. ✅ SNS (Direct Integration)
7. ✅ EventBridge
8. ✅ CloudWatch
9. ✅ Systems Manager
10. ✅ SQS
11. ✅ X-Ray
12. ✅ IAM
13. ✅ CloudFormation

## 🎉 Summary

### What's Working

- ✅ Stack deployed
- ✅ Workflow running
- ✅ Results generated
- ✅ Services visible in graph

### How to Run Again

```powershell
python scripts/run_complete_test.py
```

Then:
1. View Step Functions graph
2. Check S3 output
3. Check DynamoDB
4. Check email

---

## 🚀 Ready to Run!

**Run the program:**
```powershell
python scripts/run_complete_test.py
```

**View Step Functions graph:**
- Use URL from test output
- Or: AWS Console → Step Functions

**Check results:**
- S3 output bucket
- DynamoDB table
- Email notification
- CloudWatch dashboard

**All services are working! 🎉**

