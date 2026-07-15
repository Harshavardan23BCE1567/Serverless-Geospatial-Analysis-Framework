# 🚀 Quick Run Guide - Run SGAF Program Now

## Run the Program (3 Simple Steps)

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

### Step 2: View Step Functions Graph

**Copy the URL from the test output** and open it in your browser, OR:

1. Go to: https://console.aws.amazon.com/states/
2. Click "State machines"
3. Find "SgafStateMachine-*"
4. Click "Executions" tab
5. Click on the latest execution
6. **View the execution graph**

### Step 3: Check Results

1. **S3 Output:**
   - AWS Console → S3 → `sgafstack-outputbucket7114eb27-djibnv3zsw6s`
   - Navigate to `{dataset-id}/manifest.json`
   - Download and view

2. **SNS Email:**
   - Check: harshavardan.n2023@vitstudent.ac.in
   - Look for: "SGAF Success: Processed Dataset"
   - Check spam folder if not received

3. **DynamoDB:**
   - AWS Console → DynamoDB → Tables → JobsTable-*
   - View job records

## What You'll See in Step Functions Graph

The graph shows these **services**:

1. **EmitStartMetric** - Lambda
2. **MarkJobStarted** - **DynamoDB** (Direct Integration) ⭐
3. **StoreProcessingMetadata** - Lambda → S3 ⭐
4. **MapProcess** - Map State
   - ProcessItem (Lambda) x3
5. **AggregateResults** - Lambda
6. **UpdateDynamoDB** - Lambda
7. **NotifySuccess** - **SNS** (Direct Integration) ⭐
8. **EmitCompleteMetric** - Lambda

## Services Visible (12+)

- ✅ DynamoDB (Direct Integration)
- ✅ SNS (Direct Integration)
- ✅ S3 (via Lambda)
- ✅ Lambda (7 functions)
- ✅ CloudWatch (Metrics)
- ✅ Step Functions (Orchestration)
- ✅ EventBridge (Monitoring)
- ✅ Systems Manager (Parameter Store)
- ✅ SQS (Dead Letter Queue)
- ✅ X-Ray (Tracing)
- ✅ IAM (Permissions)
- ✅ CloudFormation (Infrastructure)

## Run Program Again

```powershell
python scripts/run_complete_test.py
```

Then:
1. View Step Functions graph
2. Check S3 output
3. Check DynamoDB
4. Check email

---

**That's it! The program is running! 🎉**

