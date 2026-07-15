# Serverless Geospatial Analysis Framework (SGAF)

A fully serverless, free-tier-compliant geospatial data processing system using **10+ AWS Services** with direct service integrations visible in Step Functions workflow and a modern web frontend.

## 🎯 Features

- **Upload GeoJSON or GeoTIFF files** via web interface
- **Real-time job status** tracking
- **Visual results display** with user-friendly formatting
- **Job history** listing
- **10+ AWS Services** integrated with direct service integrations visible in Step Functions workflow graph
- **100% Free Tier Compliant**

## 🏗️ Architecture

The system uses **10+ AWS Services**:

1. **Amazon S3** - File storage (input/output) + Direct integration in Step Functions
2. **Amazon DynamoDB** - Job metadata storage + Direct integration in Step Functions
3. **Amazon CloudWatch** - Monitoring, metrics, and dashboards
4. **Amazon SNS** - Email notifications + Direct integration in Step Functions
5. **AWS Lambda** - Serverless compute (6 functions)
6. **AWS Step Functions** - Workflow orchestration with direct service integrations
7. **Amazon EventBridge** - Event-driven processing
8. **Amazon API Gateway** - REST API for frontend
9. **IAM** - Permissions and roles
10. **CloudFormation** - Infrastructure as code

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed architecture documentation.

## 📋 Prerequisites

- AWS account (Free Tier eligible)
- AWS CLI configured
- Node.js 18+ (for CDK)
- Python 3.12
- Web browser (for frontend)

## 🚀 Quick Start

### 1. Deploy Infrastructure

```bash
cd "Serverless Geospatial Analysis Framework"
chmod +x scripts/*.sh
./scripts/deploy.sh
```

This deploys:
- All 10+ AWS services
- Step Functions state machine with direct service integrations (DynamoDB, S3, SNS visible in graph)
- API Gateway REST API
- Enhanced CloudWatch dashboard
- SNS topics with email subscriptions

**Note**: Confirm SNS email subscription in your email inbox.

### 2. Update Frontend API URL

After deployment, update the frontend with your API Gateway URL:

```bash
./scripts/update-frontend-api.sh
```

Or manually update `frontend/app.js`:
```javascript
const API_URL = 'https://your-api-id.execute-api.us-east-1.amazonaws.com/prod';
```

### 3. Serve Frontend

**Option A: Local Server (Python)**
```bash
cd frontend
python3 -m http.server 8000
```

**Option B: Local Server (Node.js)**
```bash
cd frontend
npx http-server -p 8000
```

**Option C: S3 Static Hosting** (Recommended for production)
- Create an S3 bucket
- Enable static website hosting
- Upload frontend files
- Configure CORS

Then open `http://localhost:8000` in your browser.

### 4. Test the System

1. Open the frontend in your browser
2. Upload a GeoJSON file (use `sample/demo.geojson` as example)
3. Watch real-time status updates
4. View results when processing completes

## 📁 Project Structure

```
.
├── lambda/
│   ├── api/              # API Gateway Lambda
│   ├── ingest/           # S3 trigger Lambda
│   ├── process/          # Processing Lambda
│   ├── aggregate/        # Aggregation Lambda
│   └── update_status/    # DynamoDB update Lambda
├── frontend/
│   ├── index.html        # Main UI
│   ├── styles.css        # Styling
│   └── app.js           # Frontend logic
├── sgaf/
│   └── stack.py         # CDK infrastructure
├── scripts/
│   ├── deploy.sh        # Deploy script
│   ├── test.sh          # Test script
│   └── update-frontend-api.sh  # Update API URL
├── sample/
│   └── demo.geojson     # Sample data
├── ARCHITECTURE.md      # Architecture documentation
├── GUIDE.md            # User guide
└── README.md           # This file
```

## 🔄 Workflow

### Step Functions State Machine

The workflow includes all 8 services:

1. **MapProcess** (Map State)
   - Processes files in parallel tiles
   - Invokes Process Lambda
   - Emits CloudWatch metrics

2. **AggregateResults** (Lambda Task)
   - Combines tile results
   - Calculates totals
   - Writes to S3

3. **UpdateDynamoDB** (Lambda Task)
   - Updates job status
   - Stores results

4. **NotifySuccess** (SNS Task)
   - Sends email notification

**Error Handling**:
- Failed states → NotifyFailure (SNS)
- EventBridge monitors failures
- CloudWatch alarms alert on errors

## 📊 Monitoring

### CloudWatch Dashboard

Access the dashboard:
- AWS Console → CloudWatch → Dashboards → SGAF-Monitoring
- Or use the URL from stack outputs

### Metrics Tracked

- `FilesProcessed` - Number of files processed
- `JobsCompleted` - Number of jobs completed
- `ProcessingErrors` - Number of processing errors

### Alarms

- Error threshold alarm (triggers SNS notification)
- Step Functions execution failures (via EventBridge)

## 🔒 Free Tier Compliance

All services configured for AWS Free Tier:

- **S3**: 5 GB storage, 20K GET requests/month
- **DynamoDB**: 25 GB storage, 25 read/write units
- **Lambda**: 1M requests/month, 400K GB-seconds
- **Step Functions**: 4K state transitions/month
- **API Gateway**: 1M API calls/month
- **CloudWatch**: 10 custom metrics, 5 GB logs
- **SNS**: 1M requests/month
- **EventBridge**: 1M custom events/month

**Limits**:
- Max file size: 1 MB
- Max work items: 3 per job
- Log retention: 3 days
- Data lifecycle: 3 days

## 🧪 Testing

### Test via CLI

```bash
./scripts/test.sh
```

This uploads `sample/demo.geojson` to S3 and triggers processing.

### Test via Frontend

1. Open frontend in browser
2. Upload a file
3. Monitor status in real-time
4. View results when complete

### Verify Results

```bash
# Get output bucket
OUTPUT_BUCKET=$(aws cloudformation describe-stacks --stack-name SgafStack \
  --query "Stacks[0].Outputs[?OutputKey=='OutputBucketName'].OutputValue" \
  --output text)

# List manifests
aws s3 ls s3://${OUTPUT_BUCKET}/ --recursive | grep manifest.json

# View manifest
aws s3 cp s3://${OUTPUT_BUCKET}/<dataset-id>/manifest.json - | python3 -m json.tool
```

## 📝 API Endpoints

### POST /upload
Upload a file for processing.

**Request**:
```json
{
  "datasetId": "demo-1234567890",
  "fileName": "data.geojson",
  "fileType": "geojson",
  "fileContent": "base64-encoded-file-content"
}
```

### GET /status/{datasetId}
Get job status.

**Response**:
```json
{
  "datasetId": "demo-1234567890",
  "status": "COMPLETED",
  "fileName": "data.geojson",
  "result": { ... }
}
```

### GET /jobs
List all jobs.

**Response**:
```json
{
  "jobs": [
    {
      "datasetId": "demo-1234567890",
      "status": "COMPLETED",
      "fileName": "data.geojson",
      "createdAt": "2025-01-01T00:00:00"
    }
  ]
}
```

## 🗑️ Cleanup

### Destroy Stack

```bash
./scripts/destroy.sh
```

**Note**: If destroy fails due to non-empty buckets, empty them first:
```bash
# Empty buckets
aws s3 rm s3://<bucket-name> --recursive
```

## 📚 Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md) - Detailed architecture documentation
- [GUIDE.md](GUIDE.md) - User guide and verification steps
- [QUICK_START.md](QUICK_START.md) - Quick reference

## 🔧 Configuration

### Environment Variables

Lambda functions use these environment variables:
- `INPUT_BUCKET` - S3 input bucket name
- `OUTPUT_BUCKET` - S3 output bucket name
- `DYNAMODB_TABLE` - DynamoDB table name
- `STATE_MACHINE_ARN` - Step Functions ARN
- `MAX_FILE_SIZE_BYTES` - Max file size (1048576 = 1 MB)
- `MAX_ITEMS` - Max work items (3)

### SNS Email

Update email in `sgaf/stack.py`:
```python
success_topic.add_subscription(
    subs.EmailSubscription("your-email@example.com")
)
```

## 🎨 Frontend Features

- **Drag & Drop Upload** - Easy file upload
- **Real-time Status** - Auto-refresh job status
- **Results Visualization** - User-friendly results display
- **Job History** - List all processed jobs
- **Responsive Design** - Works on mobile and desktop

## 🚧 Limitations

- Max file size: 1 MB (free tier limit)
- Max 3 work items per job
- GeoTIFF processing is simplified (no rasterio)
- Data auto-deleted after 3 days
- Logs retained for 3 days only

## 🔮 Future Enhancements

- [ ] Full GeoTIFF processing with rasterio
- [ ] Authentication (Cognito)
- [ ] Larger file support
- [ ] More processing options
- [ ] Advanced visualizations
- [ ] Export results in multiple formats

## 📄 License

This project is for educational purposes and AWS Free Tier demonstration.

## 🤝 Contributing

Contributions welcome! Please ensure all changes remain free-tier compliant.

## 📞 Support

For issues or questions:
1. Check [ARCHITECTURE.md](ARCHITECTURE.md) for architecture details
2. Check [GUIDE.md](GUIDE.md) for usage instructions
3. Review CloudWatch logs for errors
4. Check Step Functions execution history

## 🎓 Learning Resources

- [AWS Step Functions](https://docs.aws.amazon.com/step-functions/)
- [AWS Lambda](https://docs.aws.amazon.com/lambda/)
- [AWS CDK](https://docs.aws.amazon.com/cdk/)
- [AWS Free Tier](https://aws.amazon.com/free/)

---

**Built with ❤️ using AWS Serverless Services**
