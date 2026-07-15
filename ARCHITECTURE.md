# SGAF Architecture Documentation

## Overview

The Serverless Geospatial Analysis Framework (SGAF) is a fully serverless, free-tier-compliant system for processing geospatial data (GeoJSON and GeoTIFF files) using AWS services.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         FRONTEND (HTML/JS)                          │
│                    (Upload, Status, Results View)                   │
└────────────────────────────┬────────────────────────────────────────┘
                             │ HTTPS
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    SERVICE 8: API GATEWAY                           │
│              REST API: /upload, /status, /jobs                      │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    SERVICE 5: LAMBDA (API)                          │
│              Handles uploads, status queries, job listing            │
└────────────┬──────────────────────────────┬─────────────────────────┘
             │                              │
             ▼                              ▼
┌──────────────────────────┐   ┌──────────────────────────────────────┐
│  SERVICE 1: S3 (Input)   │   │   SERVICE 2: DYNAMODB                │
│  Stores uploaded files   │   │   Stores job metadata & status       │
└────────────┬─────────────┘   └──────────────────────────────────────┘
             │
             │ S3 Event Trigger
             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    SERVICE 5: LAMBDA (Ingest)                       │
│         Validates file, creates work items, starts workflow         │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│              SERVICE 6: STEP FUNCTIONS (State Machine)              │
│                                                                      │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐         │
│  │  MapProcess  │───▶│  Aggregate   │───▶│ UpdateDynamo │         │
│  │  (Parallel)  │    │   Results    │    │     DB       │         │
│  └──────┬───────┘    └──────────────┘    └──────┬───────┘         │
│         │                                        │                  │
│         │ (for each tile)                        │                  │
│         ▼                                        ▼                  │
│  ┌──────────────────────────────────────────────────────┐          │
│  │        SERVICE 5: LAMBDA (Process)                   │          │
│  │  Processes GeoJSON/GeoTIFF, calculates metrics       │          │
│  └──────────────────────────────────────────────────────┘          │
│                                                                      │
│                           ┌──────────────┐                          │
│                           │ NotifySuccess│                          │
│                           └──────┬───────┘                          │
└──────────────────────────────────┼──────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    SERVICE 4: SNS                                   │
│              Sends success/failure notifications                    │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    Email Notifications                              │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│              SERVICE 7: EVENTBRIDGE                                 │
│    Monitors Step Functions failures, triggers cleanup rules         │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│              SERVICE 3: CLOUDWATCH                                  │
│    Metrics: FilesProcessed, JobsCompleted, ProcessingErrors        │
│    Dashboard: Real-time monitoring                                  │
│    Alarms: Error threshold alerts                                   │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                    SERVICE 1: S3 (Output)                           │
│              Stores manifest.json results                           │
└─────────────────────────────────────────────────────────────────────┘
```

## 8 AWS Services Used

### 1. **Amazon S3** (Simple Storage Service)
- **Purpose**: Store input files and output results
- **Free Tier**: 5 GB storage, 20,000 GET requests, 2,000 PUT requests
- **Usage**:
  - Input bucket: Stores uploaded GeoJSON/GeoTIFF files
  - Output bucket: Stores processed manifest.json results
  - Lifecycle: Auto-delete after 3 days

### 2. **Amazon DynamoDB** (NoSQL Database)
- **Purpose**: Store job metadata and status
- **Free Tier**: 25 GB storage, 25 read/write capacity units
- **Usage**:
  - Table: `JobsTable`
  - Partition Key: `datasetId`
  - Tracks: status, fileName, fileType, createdAt, result, error

### 3. **Amazon CloudWatch** (Monitoring)
- **Purpose**: Metrics, alarms, and dashboards
- **Free Tier**: 10 custom metrics, 5 GB log ingestion, 3 dashboards
- **Usage**:
  - Metrics: FilesProcessed, JobsCompleted, ProcessingErrors
  - Alarms: Error threshold monitoring
  - Dashboard: Real-time visualization
  - Logs: Lambda and Step Functions logs

### 4. **Amazon SNS** (Simple Notification Service)
- **Purpose**: Send success/failure notifications
- **Free Tier**: 1 million requests/month
- **Usage**:
  - Success topic: Notifies on completion
  - Failure topic: Notifies on errors
  - Email subscriptions: User notifications

### 5. **AWS Lambda** (Serverless Compute)
- **Purpose**: Execute processing logic
- **Free Tier**: 1 million requests/month, 400,000 GB-seconds
- **Functions**:
  - `ApiFn`: Handle API requests
  - `IngestFn`: Validate and trigger processing
  - `ProcessFn`: Process GeoJSON/GeoTIFF files
  - `AggregateFn`: Combine results
  - `UpdateStatusFn`: Update DynamoDB

### 6. **AWS Step Functions** (Workflow Orchestration)
- **Purpose**: Coordinate the processing workflow
- **Free Tier**: 4,000 state transitions/month (Standard)
- **Workflow**:
  1. MapProcess: Parallel processing of tiles
  2. AggregateResults: Combine tile results
  3. UpdateDynamoDB: Update job status
  4. NotifySuccess: Send completion notification

### 7. **Amazon EventBridge** (Event Bus)
- **Purpose**: Event-driven processing and monitoring
- **Free Tier**: 1 million custom events/month
- **Usage**:
  - Monitor Step Functions execution failures
  - Trigger cleanup rules (optional)
  - Event routing to SNS

### 8. **Amazon API Gateway** (REST API)
- **Purpose**: Frontend API interface
- **Free Tier**: 1 million API calls/month
- **Endpoints**:
  - `POST /upload`: Upload files
  - `GET /status/{datasetId}`: Get job status
  - `GET /jobs`: List all jobs

## Step Functions Workflow Details

The state machine workflow includes all 8 services:

1. **MapProcess State** (Map)
   - Invokes Process Lambda for each tile
   - Processes GeoJSON/GeoTIFF files
   - Emits CloudWatch metrics

2. **AggregateResults State** (Lambda Task)
   - Combines results from all tiles
   - Calculates totals (points, polygons, area, centroid)
   - Writes manifest.json to S3
   - Emits CloudWatch metrics

3. **UpdateDynamoDB State** (Lambda Task)
   - Updates job status in DynamoDB
   - Stores results for API queries

4. **NotifySuccess State** (SNS Task)
   - Sends success notification via SNS
   - Includes job summary in email

**Error Handling**:
- Failed states trigger NotifyFailure (SNS)
- EventBridge monitors failures
- CloudWatch alarms alert on errors

## Data Flow

### Upload Flow
1. User uploads file via Frontend
2. Frontend calls API Gateway `/upload`
3. API Lambda validates and uploads to S3
4. API Lambda creates DynamoDB record (status: PENDING)
5. S3 event triggers Ingest Lambda
6. Ingest Lambda updates DynamoDB (status: PROCESSING)
7. Ingest Lambda starts Step Functions execution

### Processing Flow
1. Step Functions MapProcess invokes Process Lambda (per tile)
2. Process Lambda reads file from S3
3. Process Lambda processes GeoJSON/GeoTIFF
4. Process Lambda emits CloudWatch metrics
5. Step Functions AggregateResults combines results
6. Aggregate Lambda writes manifest.json to S3
7. Aggregate Lambda emits CloudWatch metrics
8. Step Functions UpdateDynamoDB updates status
9. UpdateStatus Lambda writes to DynamoDB (status: COMPLETED)
10. Step Functions NotifySuccess sends SNS notification

### Status Query Flow
1. User requests status via Frontend
2. Frontend calls API Gateway `/status/{datasetId}`
3. API Lambda queries DynamoDB
4. Returns status and results to Frontend

## Free Tier Compliance

All services are configured to stay within AWS Free Tier limits:

- **S3**: 1 MB max file size, 3-day lifecycle
- **Lambda**: 128 MB memory, 10s timeout, 3 work items max
- **Step Functions**: Standard type, max_concurrency=1
- **DynamoDB**: Pay-per-request billing
- **API Gateway**: REST API (free tier)
- **CloudWatch**: 3-day log retention
- **SNS**: Email subscriptions
- **EventBridge**: Custom event rules

## Security

- S3 buckets: Block public access, SSL enforced
- API Gateway: CORS enabled for frontend
- Lambda: IAM roles with least privilege
- DynamoDB: Encryption at rest
- All services: VPC-free (serverless)

## Monitoring

- **CloudWatch Dashboard**: Real-time metrics
- **CloudWatch Alarms**: Error threshold alerts
- **SNS Notifications**: Email alerts
- **Step Functions**: Execution history and logs
- **DynamoDB**: Job status tracking

## Scalability

- **Horizontal**: Lambda auto-scales
- **Parallel Processing**: Step Functions Map state
- **Stateless**: All state in DynamoDB/S3
- **Serverless**: No infrastructure management

## Cost Optimization

- **Lifecycle Policies**: Auto-delete old data (3 days)
- **Log Retention**: 3 days only
- **Pay-per-request**: DynamoDB on-demand
- **Free Tier**: All services within limits
- **Small Files**: 1 MB max file size

## Deployment

1. Deploy CDK stack: `./scripts/deploy.sh`
2. Update frontend API URL in `frontend/app.js`
3. Serve frontend: Use any static web server or S3 static hosting
4. Configure SNS email subscriptions
5. Access CloudWatch dashboard for monitoring

## Frontend

The frontend is a single-page application (SPA) with:
- File upload (drag & drop or click)
- Real-time status polling
- Results visualization
- Job history listing
- Responsive design

## Next Steps

1. Enable GeoTIFF processing with rasterio (if needed)
2. Add authentication (Cognito)
3. Add more processing options
4. Scale beyond free tier (if needed)
5. Add more visualization features

