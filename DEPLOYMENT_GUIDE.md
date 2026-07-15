# SGAF Deployment Guide

Complete guide to deploy the Serverless Geospatial Analysis Framework on AWS.

## Quick Start

### 1. Prerequisites

- AWS Account (Free Tier eligible)
- AWS CLI installed and configured
- Python 3.12+
- Node.js 18+
- PowerShell (Windows) or Bash (Linux/Mac)

### 2. Configure AWS Credentials

```powershell
# Configure AWS CLI
aws configure

# Enter your credentials when prompted:
# - AWS Access Key ID
# - AWS Secret Access Key  
# - Default region (e.g., us-east-1)
# - Default output format (json)
```

### 3. Update Email in Stack

Edit `sgaf/stack.py` and update the email addresses (lines ~89-94):

```python
success_topic.add_subscription(
    subs.EmailSubscription("your-email@example.com")  # Change this
)
failure_topic.add_subscription(
    subs.EmailSubscription("your-email@example.com")  # Change this
)
```

### 4. Deploy Infrastructure

**Windows:**
```powershell
cd "Serverless Geospatial Analysis Framework"
.\scripts\deploy.ps1
```

**Linux/Mac:**
```bash
cd "Serverless Geospatial Analysis Framework"
chmod +x scripts/*.sh
./scripts/deploy.sh
```

### 5. Confirm SNS Email Subscription

1. Check your email inbox
2. Find emails from AWS SNS
3. Click "Confirm subscription" for both topics
4. Verify in AWS Console → SNS → Subscriptions

### 6. Deploy Frontend

**Option A: AWS Amplify (Recommended)**

1. Go to https://console.aws.amazon.com/amplify
2. Click "New app" → "Host web app"
3. Choose "Deploy without Git provider"
4. Create a zip file of the `frontend` folder
5. Upload and deploy

**Option B: S3 Static Website (Free Tier)**

```powershell
.\scripts\s3-static-hosting.ps1
```

### 7. Test the Deployment

```powershell
.\scripts\test.ps1
```

## Detailed Steps

### Step 1: Install Dependencies

```powershell
# Install Python dependencies
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# Install CDK (if not already installed)
npm install -g aws-cdk
# Or use npx (no installation needed)
```

### Step 2: Bootstrap CDK (First Time Only)

```powershell
# CDK will bootstrap automatically, but you can do it manually:
cdk bootstrap

# Or specify account and region:
cdk bootstrap aws://YOUR_ACCOUNT_ID/us-east-1
```

### Step 3: Deploy Stack

The deployment script will:
1. Install Python dependencies
2. Bootstrap CDK (if needed)
3. Deploy the stack
4. Display stack outputs

### Step 4: Update Frontend API URL

After deployment, the frontend needs the API Gateway URL:

**Automatic (via script):**
```powershell
.\scripts\amplify-deploy.ps1
```

**Manual:**
1. Get API Gateway URL from stack outputs
2. Edit `frontend/app.js`
3. Update `const API_URL = 'YOUR_API_GATEWAY_URL';`

### Step 5: Verify Deployment

Use the checklist in `DEPLOYMENT_CHECKLIST.md` to verify:
- All services are deployed
- Step Functions workflow is correct
- API endpoints are working
- CloudWatch metrics are being emitted

## Architecture Overview

The deployment includes:

1. **S3 Buckets** (2): Input and output storage
2. **DynamoDB Table**: Job metadata storage
3. **Lambda Functions** (6): API, Ingest, Process, Aggregate, UpdateStatus, Metrics
4. **Step Functions**: Workflow orchestration
5. **API Gateway**: REST API for frontend
6. **SNS Topics** (2): Success and failure notifications
7. **EventBridge**: Event monitoring
8. **CloudWatch**: Metrics, alarms, and dashboard

## Step Functions Workflow

The state machine includes:

1. **EmitStartMetric** - Emit processing started metric
2. **MapProcess** - Parallel processing of tiles
   - ProcessItem (x3) - Process each tile
3. **AggregateResults** - Combine tile results
4. **UpdateDynamoDB** - Update job status
5. **NotifySuccess** - Send success notification
6. **EmitCompleteMetric** - Emit processing completed metric

## Viewing Results

### Step Functions Graph

1. Go to AWS Console → Step Functions
2. Click on your state machine
3. Click on an execution
4. View the execution graph showing all services

### CloudWatch Dashboard

1. Go to AWS Console → CloudWatch → Dashboards
2. Open "SGAF-Monitoring"
3. View real-time metrics and graphs

### S3 Output

1. Go to AWS Console → S3
2. Open the output bucket
3. Navigate to `{dataset-id}/manifest.json`
4. Download and view the results

## Troubleshooting

### Deployment Fails

- Check AWS credentials: `aws sts get-caller-identity`
- Check permissions: Ensure you have admin or necessary permissions
- Check region: Ensure region is supported
- Check CDK version: `cdk --version` (should be 2.x)

### SNS Email Not Received

- Check spam folder
- Verify email subscription in SNS console
- Check SNS topic configuration

### Step Functions Execution Fails

- Check CloudWatch logs for Lambda functions
- Check Step Functions execution history
- Verify all permissions are correct

### API Gateway Returns 500

- Check Lambda function logs
- Verify API Gateway integration
- Check CORS configuration

### Frontend Can't Connect

- Verify API URL is correct
- Check CORS settings in API Gateway
- Check browser console for errors

## Cost Monitoring

All services are configured for Free Tier:

- Monitor costs in AWS Cost Explorer
- Set up billing alerts
- Review CloudWatch metrics usage
- Check S3 storage usage

## Cleanup

To destroy the stack:

```powershell
cdk destroy
```

**Note**: Empty S3 buckets before destroying if deletion fails:

```powershell
# Get bucket names from stack outputs
aws s3 rm s3://BUCKET_NAME --recursive
```

## Support

For issues:
1. Check `DEPLOYMENT_CHECKLIST.md`
2. Review CloudWatch logs
3. Check Step Functions execution history
4. Review AWS service health

## Next Steps

After deployment:
1. Test with different GeoJSON files
2. Monitor CloudWatch dashboard
3. Review Step Functions execution graphs
4. Check SNS notifications
5. Monitor costs

---

**Happy Deploying! 🚀**

