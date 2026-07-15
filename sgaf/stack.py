import json
import aws_cdk as cdk
from aws_cdk import (
    Stack,
    Duration,
    RemovalPolicy,
    aws_s3 as s3,
    aws_s3_notifications as s3n,
    aws_lambda as _lambda,
    aws_iam as iam,
    aws_logs as logs,
    aws_stepfunctions as sfn,
    aws_stepfunctions_tasks as tasks,
    aws_sns as sns,
    aws_sns_subscriptions as subs,
    aws_apigateway as apigateway,
    aws_dynamodb as dynamodb,
    aws_events as events,
    aws_events_targets as targets,
    aws_cloudwatch as cloudwatch,
    aws_cloudwatch_actions as cw_actions,
    aws_sqs as sqs,
    aws_ssm as ssm,
    aws_xray as xray,
)
from constructs import Construct


class SgafStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # ============================================================================
        # SERVICE 1: S3 - Input/Output Buckets
        # ============================================================================
        input_bucket = s3.Bucket(self, "InputBucket",
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            encryption=s3.BucketEncryption.S3_MANAGED,
            enforce_ssl=True,
            lifecycle_rules=[s3.LifecycleRule(expiration=Duration.days(3))],
            removal_policy=RemovalPolicy.DESTROY,  # For easy cleanup
        )

        output_bucket = s3.Bucket(self, "OutputBucket",
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            encryption=s3.BucketEncryption.S3_MANAGED,
            enforce_ssl=True,
            lifecycle_rules=[s3.LifecycleRule(expiration=Duration.days(3))],
            removal_policy=RemovalPolicy.DESTROY,
        )

        # ============================================================================
        # SERVICE 2: DynamoDB - Job Metadata Storage
        # ============================================================================
        jobs_table = dynamodb.Table(self, "JobsTable",
            partition_key=dynamodb.Attribute(
                name="datasetId",
                type=dynamodb.AttributeType.STRING
            ),
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,  # Free tier: 25 GB storage
            removal_policy=RemovalPolicy.DESTROY,
            time_to_live_attribute="ttl",  # Optional TTL for auto-cleanup
        )

        # ============================================================================
        # SERVICE 9: SQS - Dead Letter Queue for Failed Processing
        # ============================================================================
        dlq = sqs.Queue(self, "ProcessingDLQ",
            queue_name="sgaf-processing-dlq",
            retention_period=Duration.days(14),  # Free tier: 1 million requests
            visibility_timeout=Duration.seconds(30),
        )

        # ============================================================================
        # SERVICE 10: Systems Manager Parameter Store - Configuration Storage
        # ============================================================================
        config_parameter = ssm.StringParameter(self, "SgafConfigParameter",
            parameter_name="/sgaf/config",
            string_value=json.dumps({
                "max_file_size": "1048576",
                "max_items": "3",
                "region": self.region,
            }),
            description="SGAF configuration parameters",
        )

        # ============================================================================
        # SERVICE 11: X-Ray - Distributed Tracing (Enabled for Lambda and Step Functions)
        # ============================================================================
        # X-Ray will be enabled via Lambda and Step Functions configuration

        # ============================================================================
        # SERVICE 3: CloudWatch - Metrics and Alarms
        # ============================================================================
        # CloudWatch Alarm for processing errors
        error_alarm = cloudwatch.Alarm(self, "ProcessingErrorAlarm",
            metric=cloudwatch.Metric(
                namespace="SGAF/Errors",
                metric_name="ProcessingErrors",
                statistic="Sum",
                period=Duration.minutes(5),
            ),
            threshold=5,
            evaluation_periods=1,
            alarm_description="Alert when processing errors exceed threshold",
        )

        # CloudWatch Dashboard
        dashboard = cloudwatch.Dashboard(self, "SGAFDashboard",
            dashboard_name="SGAF-Monitoring"
        )

        # ============================================================================
        # SERVICE 4: SNS - Notifications
        # ============================================================================
        success_topic = sns.Topic(self, "SgafSuccess")
        failure_topic = sns.Topic(self, "SgafFailure")

        success_topic.add_subscription(
            subs.EmailSubscription("harshavardan.n2023@vitstudent.ac.in")
        )
        failure_topic.add_subscription(
            subs.EmailSubscription("harshavardan.n2023@vitstudent.ac.in")
        )

        # Add SNS action to CloudWatch alarm
        error_alarm.add_alarm_action(cw_actions.SnsAction(failure_topic))

        common_env = {
            "INPUT_BUCKET": input_bucket.bucket_name,
            "OUTPUT_BUCKET": output_bucket.bucket_name,
            "DYNAMODB_TABLE": jobs_table.table_name,
            "MAX_FILE_SIZE_BYTES": "1048576",  # 1 MiB cap
            "MAX_ITEMS": "3"
        }

        # ============================================================================
        # SERVICE 5: Lambda Functions
        # ============================================================================

        # Process Lambda (invoked by Step Functions Map)
        process_fn = _lambda.Function(self, "ProcessFn",
            code=_lambda.Code.from_asset("lambda/process"),
            handler="app.handler",
            runtime=_lambda.Runtime.PYTHON_3_12,
            memory_size=128,
            timeout=Duration.seconds(10),
            environment=common_env,
            log_retention=logs.RetentionDays.THREE_DAYS,
            tracing=_lambda.Tracing.ACTIVE,  # Enable X-Ray tracing
            dead_letter_queue=dlq,  # Use SQS DLQ for failed invocations
        )
        output_bucket.grant_read_write(process_fn)
        input_bucket.grant_read(process_fn)
        jobs_table.grant_read_data(process_fn)
        jobs_table.grant_write_data(process_fn)
        process_fn.add_to_role_policy(iam.PolicyStatement(
            actions=["cloudwatch:PutMetricData"],
            resources=["*"],
        ))

        # Aggregate Lambda
        aggregate_fn = _lambda.Function(self, "AggregateFn",
            code=_lambda.Code.from_asset("lambda/aggregate"),
            handler="app.handler",
            runtime=_lambda.Runtime.PYTHON_3_12,
            memory_size=128,
            timeout=Duration.seconds(10),
            environment=common_env,
            log_retention=logs.RetentionDays.THREE_DAYS,
            tracing=_lambda.Tracing.ACTIVE,  # Enable X-Ray tracing
        )
        output_bucket.grant_read_write(aggregate_fn)
        aggregate_fn.add_to_role_policy(iam.PolicyStatement(
            actions=["cloudwatch:PutMetricData"],
            resources=["*"],
        ))

        # Update Status Lambda (updates DynamoDB)
        update_status_fn = _lambda.Function(self, "UpdateStatusFn",
            code=_lambda.Code.from_asset("lambda/update_status"),
            handler="app.handler",
            runtime=_lambda.Runtime.PYTHON_3_12,
            memory_size=128,
            timeout=Duration.seconds(10),
            environment={
                **common_env,
                "CONFIG_PARAMETER": config_parameter.parameter_name,  # Add SSM parameter reference
            },
            log_retention=logs.RetentionDays.THREE_DAYS,
            tracing=_lambda.Tracing.ACTIVE,  # Enable X-Ray tracing
        )
        # Grant read access to SSM parameter
        config_parameter.grant_read(update_status_fn)
        jobs_table.grant_read_data(update_status_fn)
        jobs_table.grant_write_data(update_status_fn)
        output_bucket.grant_read(update_status_fn)

        # Update aggregate function environment
        aggregate_fn.add_environment("UPDATE_STATUS_FUNCTION", update_status_fn.function_name)
        aggregate_fn.add_to_role_policy(iam.PolicyStatement(
            actions=["lambda:InvokeFunction"],
            resources=[update_status_fn.function_arn],
        ))

        # Metrics Lambda (for Step Functions workflow)
        metrics_fn = _lambda.Function(self, "MetricsFn",
            code=_lambda.Code.from_asset("lambda/metrics"),
            handler="app.handler",
            runtime=_lambda.Runtime.PYTHON_3_12,
            memory_size=128,
            timeout=Duration.seconds(5),
            log_retention=logs.RetentionDays.THREE_DAYS,
            tracing=_lambda.Tracing.ACTIVE,  # Enable X-Ray tracing
        )
        metrics_fn.add_to_role_policy(iam.PolicyStatement(
            actions=["cloudwatch:PutMetricData"],
            resources=["*"],
        ))

        # API Lambda
        api_fn = _lambda.Function(self, "ApiFn",
            code=_lambda.Code.from_asset("lambda/api"),
            handler="app.handler",
            runtime=_lambda.Runtime.PYTHON_3_12,
            memory_size=128,
            timeout=Duration.seconds(10),
            environment={
                **common_env,
                "CONFIG_PARAMETER": config_parameter.parameter_name,  # Add SSM parameter reference
            },
            log_retention=logs.RetentionDays.THREE_DAYS,
            tracing=_lambda.Tracing.ACTIVE,  # Enable X-Ray tracing
        )
        # Grant read access to SSM parameter
        config_parameter.grant_read(api_fn)
        input_bucket.grant_read_write(api_fn)
        jobs_table.grant_read_data(api_fn)
        jobs_table.grant_write_data(api_fn)
        # API function will get state machine ARN via environment variable after state machine is created

        # Ingest Lambda: triggered by S3, validates and starts Step Functions
        ingest_fn = _lambda.Function(self, "IngestFn",
            code=_lambda.Code.from_asset("lambda/ingest"),
            handler="app.handler",
            runtime=_lambda.Runtime.PYTHON_3_12,
            memory_size=128,
            timeout=Duration.seconds(10),
            environment={
                **common_env,
                "CONFIG_PARAMETER": config_parameter.parameter_name,  # Add SSM parameter reference
            },
            log_retention=logs.RetentionDays.THREE_DAYS,
            tracing=_lambda.Tracing.ACTIVE,  # Enable X-Ray tracing
        )
        # Grant read access to SSM parameter
        config_parameter.grant_read(ingest_fn)
        input_bucket.grant_read(ingest_fn)
        jobs_table.grant_read_data(ingest_fn)
        jobs_table.grant_write_data(ingest_fn)
        ingest_fn.add_to_role_policy(iam.PolicyStatement(
            actions=["cloudwatch:PutMetricData"],
            resources=["*"],
        ))

        # ============================================================================
        # SERVICE 6: Step Functions - Workflow Orchestration
        # ============================================================================
        
        # DynamoDB PutItem task - Mark job as started (direct DynamoDB integration)
        # This makes DynamoDB visible in the Step Functions graph
        mark_job_started = tasks.DynamoPutItem(self, "MarkJobStarted",
            table=jobs_table,
            item={
                "datasetId": tasks.DynamoAttributeValue.from_string(
                    sfn.JsonPath.string_at("$.datasetId")
                ),
                "status": tasks.DynamoAttributeValue.from_string("PROCESSING"),
            },
            result_path=sfn.JsonPath.DISCARD,
        )

        # Update DynamoDB task - Mark job as completed (via Lambda for complex updates)
        update_dynamodb_task = tasks.LambdaInvoke(self, "UpdateDynamoDB",
            lambda_function=update_status_fn,
            payload_response_only=True,
        )
        
        # Lambda function to store processing metadata in S3
        store_metadata_fn = _lambda.Function(self, "StoreMetadataFn",
            code=_lambda.Code.from_asset("lambda/store_metadata"),
            handler="app.handler",
            runtime=_lambda.Runtime.PYTHON_3_12,
            memory_size=128,
            timeout=Duration.seconds(5),
            environment={
                "OUTPUT_BUCKET": output_bucket.bucket_name,
            },
            log_retention=logs.RetentionDays.THREE_DAYS,
            tracing=_lambda.Tracing.ACTIVE,
        )
        output_bucket.grant_write(store_metadata_fn)
        
        # S3 PutObject task via Lambda - Store processing metadata
        # This makes S3 visible in the Step Functions graph through Lambda
        store_metadata = tasks.LambdaInvoke(self, "StoreProcessingMetadata",
            lambda_function=store_metadata_fn,
            payload=sfn.TaskInput.from_object({
                "datasetId": sfn.JsonPath.string_at("$.datasetId"),
                "numTiles": sfn.JsonPath.string_at("$.numTiles"),
            }),
            payload_response_only=True,
        )

        # Process task
        process_task = tasks.LambdaInvoke(self, "ProcessItem",
            lambda_function=process_fn,
            payload_response_only=True,
        )

        # Map state for parallel processing
        map_state = sfn.Map(self, "MapProcess",
            items_path=sfn.JsonPath.string_at("$.workItems"),
            max_concurrency=1
        ).iterator(process_task)

        # Aggregate task
        aggregate_task = tasks.LambdaInvoke(self, "AggregateResults",
            lambda_function=aggregate_fn,
            payload_response_only=True,
        )

        # SNS Success notification
        notify_success = tasks.SnsPublish(self, "NotifySuccess",
            topic=success_topic,
            subject="SGAF Success: Processed Dataset",
            message=sfn.TaskInput.from_text(
                sfn.JsonPath.format(
                    'Dataset processed successfully. DatasetId: {}, Points: {}, Polygons: {}, Area: {}',
                    sfn.JsonPath.string_at("$.summary.datasetId"),
                    sfn.JsonPath.string_at("$.summary.pointCount"),
                    sfn.JsonPath.string_at("$.summary.polygonCount"),
                    sfn.JsonPath.string_at("$.summary.polygonArea")
                )
            ),
        )

        # SNS Failure notification
        notify_failure = tasks.SnsPublish(self, "NotifyFailure",
            topic=failure_topic,
            message=sfn.TaskInput.from_json_path_at("$"),
        )

        # Metrics Lambda tasks for Step Functions workflow
        emit_start_metric = tasks.LambdaInvoke(self, "EmitStartMetric",
            lambda_function=metrics_fn,
            payload=sfn.TaskInput.from_object({
                "metricName": "ProcessingStarted",
                "value": 1,
                "namespace": "SGAF/Processing",
                "dimensions": {
                    "Service": "StepFunctions",
                    "Workflow": "SGAF"
                }
            }),
            payload_response_only=True,
        )

        emit_complete_metric = tasks.LambdaInvoke(self, "EmitCompleteMetric",
            lambda_function=metrics_fn,
            payload=sfn.TaskInput.from_object({
                "metricName": "ProcessingCompleted",
                "value": 1,
                "namespace": "SGAF/Processing",
                "dimensions": {
                    "Service": "StepFunctions",
                    "Workflow": "SGAF"
                }
            }),
            payload_response_only=True,
        )

        # Error handling - add catch blocks for all tasks
        emit_start_metric.add_catch(notify_failure, result_path="$.error")
        mark_job_started.add_catch(notify_failure, result_path="$.error")
        store_metadata.add_catch(notify_failure, result_path="$.error")
        map_state.add_catch(notify_failure, result_path="$.error")
        aggregate_task.add_catch(notify_failure, result_path="$.error")
        update_dynamodb_task.add_catch(notify_failure, result_path="$.error")
        notify_success.add_catch(notify_failure, result_path="$.error")
        emit_complete_metric.add_catch(notify_failure, result_path="$.error")

        # Enhanced workflow definition with more service integrations visible in graph
        # Start Metric -> Mark Job Started (DynamoDB) -> Store Metadata (S3) -> Map -> Aggregate -> Update DynamoDB -> Notify (SNS) -> Complete Metric
        definition = (
            emit_start_metric
            .next(mark_job_started)
            .next(store_metadata)
            .next(map_state)
            .next(aggregate_task)
            .next(update_dynamodb_task)
            .next(notify_success)
            .next(emit_complete_metric)
        )

        state_machine = sfn.StateMachine(self, "SgafStateMachine",
            definition=definition,
            timeout=Duration.minutes(2),
            state_machine_type=sfn.StateMachineType.STANDARD,
            tracing_enabled=True,  # Enable X-Ray tracing for Step Functions
            logs=sfn.LogOptions(
                destination=logs.LogGroup(self, "SgafSfnLogs",
                    retention=logs.RetentionDays.THREE_DAYS
                ),
                level=sfn.LogLevel.ALL,
                include_execution_data=True,  # Include execution data in logs
            )
        )

        # Grant permissions
        state_machine.grant_start_execution(ingest_fn)
        state_machine.grant_start_execution(api_fn)
        api_fn.add_environment("STATE_MACHINE_ARN", state_machine.state_machine_arn)

        # Update ingest function environment
        ingest_fn.add_environment("STATE_MACHINE_ARN", state_machine.state_machine_arn)
        
        # Grant state machine permissions for direct DynamoDB integration
        jobs_table.grant_write_data(state_machine)

        # ============================================================================
        # SERVICE 7: EventBridge - Event-Driven Processing
        # ============================================================================
        
        # EventBridge rule to trigger periodic cleanup (optional)
        cleanup_rule = events.Rule(self, "CleanupRule",
            schedule=events.Schedule.rate(Duration.days(1)),
            enabled=False,  # Disabled by default, can be enabled for cleanup
            description="Daily cleanup of old jobs"
        )

        # EventBridge rule for monitoring Step Functions executions
        sfn_event_rule = events.Rule(self, "StepFunctionsEventRule",
            event_pattern=events.EventPattern(
                source=["aws.states"],
                detail_type=["Step Functions Execution Status Change"],
                detail={
                    "status": ["FAILED", "TIMED_OUT", "ABORTED"]
                }
            ),
            description="Monitor failed Step Functions executions"
        )
        sfn_event_rule.add_target(targets.SnsTopic(failure_topic))

        # ============================================================================
        # SERVICE 8: API Gateway - REST API for Frontend
        # ============================================================================
        
        api = apigateway.RestApi(self, "SgafApi",
            rest_api_name="SGAF Geospatial API",
            description="API for uploading and querying geospatial data",
            default_cors_preflight_options=apigateway.CorsOptions(
                allow_origins=apigateway.Cors.ALL_ORIGINS,
                allow_methods=apigateway.Cors.ALL_METHODS,
                allow_headers=["Content-Type", "X-Amz-Date", "Authorization"],
            ),
            deploy=True,
            deploy_options=apigateway.StageOptions(
                stage_name="prod",
                logging_level=apigateway.MethodLoggingLevel.INFO,
                data_trace_enabled=True,
            ),
        )

        # Upload endpoint
        upload_resource = api.root.add_resource("upload")
        upload_resource.add_method("POST",
            apigateway.LambdaIntegration(api_fn),
            method_responses=[
                apigateway.MethodResponse(
                    status_code="200",
                    response_parameters={
                        "method.response.header.Access-Control-Allow-Origin": True,
                    }
                )
            ]
        )

        # Status endpoint
        status_resource = api.root.add_resource("status").add_resource("{datasetId}")
        status_resource.add_method("GET",
            apigateway.LambdaIntegration(api_fn),
            method_responses=[
                apigateway.MethodResponse(
                    status_code="200",
                    response_parameters={
                        "method.response.header.Access-Control-Allow-Origin": True,
                    }
                )
            ]
        )

        # Jobs list endpoint
        jobs_resource = api.root.add_resource("jobs")
        jobs_resource.add_method("GET",
            apigateway.LambdaIntegration(api_fn),
            method_responses=[
                apigateway.MethodResponse(
                    status_code="200",
                    response_parameters={
                        "method.response.header.Access-Control-Allow-Origin": True,
                    }
                )
            ]
        )

        # OPTIONS for CORS
        for resource in [upload_resource, status_resource, jobs_resource]:
            resource.add_method("OPTIONS",
                apigateway.MockIntegration(
                    integration_responses=[
                        apigateway.IntegrationResponse(
                            status_code="200",
                            response_parameters={
                                "method.response.header.Access-Control-Allow-Origin": "'*'",
                                "method.response.header.Access-Control-Allow-Headers": "'Content-Type'",
                                "method.response.header.Access-Control-Allow-Methods": "'GET,POST,OPTIONS'",
                            }
                        )
                    ],
                    request_templates={"application/json": '{"statusCode": 200}'},
                ),
                method_responses=[
                    apigateway.MethodResponse(
                        status_code="200",
                        response_parameters={
                            "method.response.header.Access-Control-Allow-Origin": True,
                            "method.response.header.Access-Control-Allow-Headers": True,
                            "method.response.header.Access-Control-Allow-Methods": True,
                        }
                    )
                ]
            )

        # S3 event: trigger ingest on object created
        input_bucket.add_event_notification(
            s3.EventType.OBJECT_CREATED_PUT,
            s3n.LambdaDestination(ingest_fn)
        )

        # ============================================================================
        # CloudWatch Dashboard Widgets - Enhanced with more metrics
        # ============================================================================
        
        dashboard.add_widgets(
            # Row 1: Key Metrics
            cloudwatch.Row(
                cloudwatch.SingleValueWidget(
                    metric=cloudwatch.Metric(
                        namespace="SGAF/Ingestion",
                        metric_name="FilesIngested",
                        statistic="Sum",
                        period=Duration.minutes(5),
                    ),
                    title="Files Ingested",
                    width=4,
                ),
                cloudwatch.SingleValueWidget(
                    metric=cloudwatch.Metric(
                        namespace="SGAF/Processing",
                        metric_name="FilesProcessed",
                        statistic="Sum",
                        period=Duration.minutes(5),
                    ),
                    title="Files Processed",
                    width=4,
                ),
                cloudwatch.SingleValueWidget(
                    metric=cloudwatch.Metric(
                        namespace="SGAF/Aggregation",
                        metric_name="JobsCompleted",
                        statistic="Sum",
                        period=Duration.minutes(5),
                    ),
                    title="Jobs Completed",
                    width=4,
                ),
            ),
            # Row 2: Processing Metrics Graph
            cloudwatch.GraphWidget(
                title="Processing Metrics Over Time",
                left=[
                    cloudwatch.Metric(
                        namespace="SGAF/Ingestion",
                        metric_name="FilesIngested",
                        statistic="Sum",
                        period=Duration.minutes(5),
                        label="Files Ingested",
                        color=cloudwatch.Color.BLUE,
                    ),
                    cloudwatch.Metric(
                        namespace="SGAF/Processing",
                        metric_name="FilesProcessed",
                        statistic="Sum",
                        period=Duration.minutes(5),
                        label="Files Processed",
                        color=cloudwatch.Color.GREEN,
                    ),
                    cloudwatch.Metric(
                        namespace="SGAF/Aggregation",
                        metric_name="JobsCompleted",
                        statistic="Sum",
                        period=Duration.minutes(5),
                        label="Jobs Completed",
                        color=cloudwatch.Color.ORANGE,
                    ),
                    cloudwatch.Metric(
                        namespace="SGAF/Processing",
                        metric_name="ProcessingStarted",
                        statistic="Sum",
                        period=Duration.minutes(5),
                        label="Processing Started",
                    ),
                    cloudwatch.Metric(
                        namespace="SGAF/Processing",
                        metric_name="ProcessingCompleted",
                        statistic="Sum",
                        period=Duration.minutes(5),
                        label="Processing Completed",
                    ),
                ],
                width=24,
            ),
            # Row 3: Error Monitoring
            cloudwatch.Row(
                cloudwatch.AlarmWidget(
                    alarm=error_alarm,
                    title="Processing Errors Alarm",
                    width=12,
                ),
                cloudwatch.GraphWidget(
                    title="Error Metrics",
                    left=[
                        cloudwatch.Metric(
                            namespace="SGAF/Errors",
                            metric_name="ProcessingErrors",
                            statistic="Sum",
                            period=Duration.minutes(5),
                            label="Processing Errors",
                            color=cloudwatch.Color.RED,
                        ),
                    ],
                    width=12,
                ),
            ),
            # Row 4: Step Functions Metrics
            cloudwatch.GraphWidget(
                title="Step Functions Execution Metrics",
                left=[
                    cloudwatch.Metric(
                        namespace="AWS/States",
                        metric_name="ExecutionsStarted",
                        statistic="Sum",
                        dimensions_map={
                            "StateMachineArn": state_machine.state_machine_arn,
                        },
                        period=Duration.minutes(5),
                        label="Executions Started",
                    ),
                    cloudwatch.Metric(
                        namespace="AWS/States",
                        metric_name="ExecutionsSucceeded",
                        statistic="Sum",
                        dimensions_map={
                            "StateMachineArn": state_machine.state_machine_arn,
                        },
                        period=Duration.minutes(5),
                        label="Executions Succeeded",
                        color=cloudwatch.Color.GREEN,
                    ),
                    cloudwatch.Metric(
                        namespace="AWS/States",
                        metric_name="ExecutionsFailed",
                        statistic="Sum",
                        dimensions_map={
                            "StateMachineArn": state_machine.state_machine_arn,
                        },
                        period=Duration.minutes(5),
                        label="Executions Failed",
                        color=cloudwatch.Color.RED,
                    ),
                ],
                width=24,
            ),
        )

        # ============================================================================
        # Outputs
        # ============================================================================

        cdk.CfnOutput(self, "InputBucketName", value=input_bucket.bucket_name)
        cdk.CfnOutput(self, "OutputBucketName", value=output_bucket.bucket_name)
        cdk.CfnOutput(self, "StateMachineArn", value=state_machine.state_machine_arn)
        cdk.CfnOutput(self, "ApiGatewayUrl", value=api.url)
        cdk.CfnOutput(self, "SuccessTopicArn", value=success_topic.topic_arn)
        cdk.CfnOutput(self, "FailureTopicArn", value=failure_topic.topic_arn)
        cdk.CfnOutput(self, "DynamoDBTableName", value=jobs_table.table_name)
        cdk.CfnOutput(self, "CloudWatchDashboard", value=f"https://console.aws.amazon.com/cloudwatch/home?region={self.region}#dashboards:name=SGAF-Monitoring")
        cdk.CfnOutput(self, "DLQUrl", value=dlq.queue_url)
        cdk.CfnOutput(self, "ConfigParameterName", value=config_parameter.parameter_name)
        cdk.CfnOutput(self, "XRayTracingEnabled", value="true")
