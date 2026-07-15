# AWS Services Summary - SGAF Stack

## Total Services: **12+ AWS Services**

### Core Services (10+)

1. **Amazon S3** - File storage (Input/Output buckets)
   - Input bucket for uploaded files
   - Output bucket for processed results
   - Lifecycle policies for auto-cleanup
   - Encryption at rest

2. **Amazon DynamoDB** - Job metadata storage
   - JobsTable for job tracking
   - Direct integration in Step Functions (MarkJobStarted task)
   - Pay-per-request billing (free tier)

3. **AWS Lambda** - Serverless compute (7 functions)
   - ApiFn - API Gateway handler
   - IngestFn - S3 trigger handler
   - ProcessFn - GeoJSON/GeoTIFF processor (x3 in parallel)
   - AggregateFn - Results aggregator
   - UpdateStatusFn - DynamoDB updater
   - MetricsFn - CloudWatch metrics emitter
   - StoreMetadataFn - S3 metadata writer
   - All functions have X-Ray tracing enabled

4. **AWS Step Functions** - Workflow orchestration
   - State machine with 9+ states
   - Direct DynamoDB integration
   - Direct SNS integration
   - X-Ray tracing enabled
   - CloudWatch Logs integration

5. **Amazon API Gateway** - REST API
   - REST API for frontend
   - CORS enabled
   - Three endpoints: /upload, /status/{datasetId}, /jobs

6. **Amazon SNS** - Email notifications
   - Success topic with email subscription
   - Failure topic with email subscription
   - Direct integration in Step Functions (NotifySuccess task)
   - CloudWatch alarm actions

7. **Amazon EventBridge** - Event-driven processing
   - Rule for monitoring Step Functions failures
   - SNS target for failure notifications
   - Custom event patterns

8. **Amazon CloudWatch** - Monitoring and observability
   - Metrics (custom namespaces)
   - Alarms (error threshold)
   - Dashboard (SGAF-Monitoring)
   - Logs (Lambda and Step Functions)
   - Log Groups with retention

9. **AWS Systems Manager Parameter Store** - Configuration storage
   - Parameter: /sgaf/config
   - Stores configuration (max file size, max items, region)
   - Used by Lambda functions

10. **Amazon SQS** - Dead Letter Queue
    - Queue: sgaf-processing-dlq
    - 14-day retention
    - For failed processing (future use)

11. **AWS X-Ray** - Distributed tracing
    - Enabled for all Lambda functions
    - Enabled for Step Functions
    - Service map and trace analysis

12. **AWS IAM** - Permissions and roles
    - Roles for Lambda functions
    - Policies for service access
    - Least privilege principles

13. **AWS CloudFormation** - Infrastructure as code
    - Stack: SgafStack
    - Automated deployment
    - Resource management

## Step Functions Graph - Services Visible

The state machine execution graph shows these service integrations:

1. **EmitStartMetric** - Lambda (CloudWatch Metrics)
2. **MarkJobStarted** - **DynamoDB** (Direct Integration) ⭐
3. **StoreProcessingMetadata** - Lambda → S3 ⭐
4. **MapProcess** - Map State
   - **ProcessItem** - Lambda (x3 parallel tasks)
5. **AggregateResults** - Lambda
6. **UpdateDynamoDB** - Lambda
7. **NotifySuccess** - **SNS** (Direct Integration) ⭐
8. **EmitCompleteMetric** - Lambda (CloudWatch Metrics)

**Total: 8+ service integrations visible in the graph**

## Service Integration Details

### Direct Service Integrations in Step Functions

1. **DynamoDB PutItem** - Direct integration
   - Task: MarkJobStarted
   - Updates job status to PROCESSING
   - Visible in Step Functions graph

2. **SNS Publish** - Direct integration
   - Task: NotifySuccess
   - Sends success notification
   - Visible in Step Functions graph

3. **Lambda Invoke** - Multiple integrations
   - EmitStartMetric
   - ProcessItem (x3)
   - StoreProcessingMetadata
   - AggregateResults
   - UpdateDynamoDB
   - EmitCompleteMetric

### Service Dependencies

- **S3** → Triggers Lambda (IngestFn)
- **Lambda** → Reads from S3, writes to S3
- **Lambda** → Reads/writes DynamoDB
- **Lambda** → Publishes CloudWatch metrics
- **Step Functions** → Invokes Lambda functions
- **Step Functions** → Writes to DynamoDB
- **Step Functions** → Publishes to SNS
- **EventBridge** → Monitors Step Functions
- **EventBridge** → Triggers SNS
- **CloudWatch** → Monitors all services
- **API Gateway** → Invokes Lambda (ApiFn)
- **SSM Parameter Store** → Provides configuration to Lambda

## Free Tier Compliance

All services are configured for AWS Free Tier:

- **S3**: 5 GB storage, 20K GET requests/month
- **DynamoDB**: 25 GB storage, pay-per-request
- **Lambda**: 1M requests/month, 400K GB-seconds
- **Step Functions**: 4K state transitions/month
- **API Gateway**: 1M API calls/month
- **CloudWatch**: 10 custom metrics, 5 GB logs
- **SNS**: 1M requests/month
- **EventBridge**: 1M custom events/month
- **SSM Parameter Store**: 10,000 parameters (free tier)
- **SQS**: 1M requests/month (free tier)
- **X-Ray**: 100K traces/month (free tier)

## Service Count Summary

**Total: 13 AWS Services**

1. S3
2. DynamoDB
3. Lambda (7 functions)
4. Step Functions
5. API Gateway
6. SNS
7. EventBridge
8. CloudWatch
9. Systems Manager (Parameter Store)
10. SQS
11. X-Ray
12. IAM
13. CloudFormation

## Enhanced Features

### X-Ray Tracing
- All Lambda functions have X-Ray tracing enabled
- Step Functions has X-Ray tracing enabled
- Service map and trace analysis available

### Enhanced Monitoring
- CloudWatch Dashboard with multiple widgets
- Custom metrics in multiple namespaces
- Error alarms with SNS notifications
- Step Functions execution metrics

### Configuration Management
- SSM Parameter Store for configuration
- Environment variables for Lambda functions
- Centralized configuration management

### Error Handling
- Dead Letter Queue (SQS) for failed processing
- Error alarms in CloudWatch
- Failure notifications via SNS
- EventBridge rules for monitoring

---

**All services are deployed and ready to use! 🚀**

