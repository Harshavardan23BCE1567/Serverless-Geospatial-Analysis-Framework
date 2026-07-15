# Deploy SGAF to AWS - Step by Step

## Prerequisites Check

Before deploying, ensure you have:

- [x] ✅ Python 3.12+ installed
- [x] ✅ Node.js 18+ installed (v22.21.0 detected)
- [ ] ⚠️ AWS CLI installed and configured
- [ ] ⚠️ AWS credentials configured

## Step 1: Install AWS CLI

**Download and install AWS CLI:**
1. Go to: https://aws.amazon.com/cli/
2. Download AWS CLI for Windows
3. Install it
4. Restart your terminal/PowerShell

**Verify installation:**
```powershell
aws --version
```

## Step 2: Configure AWS Credentials

**Configure AWS CLI with your credentials:**
```powershell
aws configure
```

**Enter the following when prompted:**
- AWS Access Key ID: `[Your Access Key]`
- AWS Secret Access Key: `[Your Secret Key]`
- Default region: `us-east-1`
- Default output format: `json`

**Verify credentials:**
```powershell
aws sts get-caller-identity
```

You should see your account ID: `841722555450`

## Step 3: Deploy Infrastructure

**Run the deployment script:**
```powershell
cd "d:\Downloads\Serverless Geospatial Analysis Framework\Serverless Geospatial Analysis Framework"
.\scripts\deploy.ps1
```

**Or deploy manually:**
```powershell
# Set environment variables
$env:CDK_DEFAULT_ACCOUNT = "841722555450"
$env:CDK_DEFAULT_REGION = "us-east-1"

# Install dependencies
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# Bootstrap CDK (first time only)
npx --yes aws-cdk@2 bootstrap aws://841722555450/us-east-1

# Deploy stack
npx --yes aws-cdk@2 deploy --require-approval never
```

**Expected output:**
- Stack deployment starts
- Resources are created
- Stack outputs are displayed
- API Gateway URL is shown

## Step 4: Confirm SNS Email Subscription

1. Check your email: `harshavardan.n2023@vitstudent.ac.in`
2. Look for emails from AWS SNS
3. Click "Confirm subscription" for both topics:
   - Success topic
   - Failure topic
4. Verify in AWS Console → SNS → Subscriptions

## Step 5: Deploy Frontend to AWS Amplify

### Option A: AWS Amplify Console (Recommended)

1. **Go to AWS Amplify Console:**
   - https://console.aws.amazon.com/amplify
   - Or: AWS Console → Services → AWS Amplify

2. **Create new app:**
   - Click "New app" → "Host web app"
   - Choose "Deploy without Git provider"
   - App name: `sgaf-frontend`

3. **Upload frontend:**
   - Create a zip file of the `frontend` folder:
     ```powershell
     cd frontend
     Compress-Archive -Path * -DestinationPath ..\frontend.zip
     ```
   - Upload `frontend.zip` in Amplify Console
   - Click "Save and deploy"

4. **Update API URL:**
   - After deployment, get the API Gateway URL from stack outputs
   - In Amplify Console → App settings → Environment variables
   - Add: `API_URL` = `[Your API Gateway URL]`
   - Or update `frontend/app.js` before zipping

5. **Get frontend URL:**
   - After deployment completes, get the Amplify app URL
   - This is your frontend URL

### Option B: Update Frontend Before Amplify Deployment

**Update API URL in frontend:**
```powershell
# Get API Gateway URL from stack outputs
$apiUrl = aws cloudformation describe-stacks --stack-name SgafStack --query "Stacks[0].Outputs[?OutputKey=='ApiGatewayUrl'].OutputValue" --output text

# Update frontend/app.js
$appJs = Get-Content frontend/app.js -Raw
$appJs = $appJs -replace "const API_URL = 'YOUR_API_GATEWAY_URL';", "const API_URL = '$apiUrl';"
Set-Content frontend/app.js -Value $appJs

# Create zip for Amplify
cd frontend
Compress-Archive -Path * -DestinationPath ..\frontend.zip
```

## Step 6: Test the Deployment

**Run the test script:**
```powershell
.\scripts\test.ps1
```

**Or test manually:**
1. Open frontend URL in browser
2. Upload `sample/demo.geojson`
3. Wait for processing
4. Check results

## Step 7: Verify All Functionalities

Follow the `FUNCTIONALITY_CHECK_GUIDE.md` to verify:
- ✅ Step Functions graph shows all services
- ✅ SNS email is received
- ✅ Frontend works
- ✅ API endpoints work
- ✅ All services are functioning

## Stack Outputs

After deployment, note these outputs:

- **API Gateway URL**: `https://xxxxx.execute-api.us-east-1.amazonaws.com/prod`
- **Input Bucket**: `sgafstack-inputbucket-xxxxx`
- **Output Bucket**: `sgafstack-outputbucket-xxxxx`
- **State Machine ARN**: `arn:aws:states:us-east-1:841722555450:stateMachine:SgafStateMachine-xxxxx`
- **CloudWatch Dashboard**: `https://console.aws.amazon.com/cloudwatch/home?region=us-east-1#dashboards:name=SGAF-Monitoring`

## Troubleshooting

### AWS CLI Not Found
- Install AWS CLI from https://aws.amazon.com/cli/
- Restart terminal after installation

### Credentials Not Configured
- Run `aws configure`
- Enter your AWS Access Key ID and Secret Access Key

### Deployment Fails
- Check AWS credentials: `aws sts get-caller-identity`
- Check region: Ensure us-east-1 is available
- Check permissions: Ensure you have admin or necessary permissions

### SNS Email Not Received
- Check spam folder
- Verify email subscription in SNS console
- Check email address is correct: `harshavardan.n2023@vitstudent.ac.in`

### Frontend Not Working
- Verify API Gateway URL is correct
- Check CORS settings
- Check browser console for errors

## Quick Commands

```powershell
# Deploy stack
.\scripts\deploy.ps1

# Test deployment
.\scripts\test.ps1

# Get stack outputs
aws cloudformation describe-stacks --stack-name SgafStack --query "Stacks[0].Outputs"

# Get API Gateway URL
aws cloudformation describe-stacks --stack-name SgafStack --query "Stacks[0].Outputs[?OutputKey=='ApiGatewayUrl'].OutputValue" --output text

# View CloudWatch dashboard
# Go to: https://console.aws.amazon.com/cloudwatch/home?region=us-east-1#dashboards:name=SGAF-Monitoring
```

## Next Steps

After successful deployment:

1. ✅ Verify Step Functions graph shows all services
2. ✅ Test file upload via frontend
3. ✅ Check SNS email notifications
4. ✅ Verify CloudWatch metrics
5. ✅ Check all functionalities using the checklist

---

**Ready to deploy? Follow the steps above!**

