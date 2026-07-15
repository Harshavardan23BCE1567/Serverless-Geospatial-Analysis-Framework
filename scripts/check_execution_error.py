#!/usr/bin/env python3
"""Check Step Functions execution error details"""
import boto3
import json
import os

os.environ['AWS_ACCESS_KEY_ID'] = 'REPLACE_WITH_AWS_ACCESS_KEY_ID'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'JQ9emra8+usA6ZoYgHUAs9sKhijLyKRRTL9P9hq2'
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

sfn = boto3.client('stepfunctions')
cf = boto3.client('cloudformation')

# Get state machine ARN
stack = cf.describe_stacks(StackName='SgafStack')
outputs = {o['OutputKey']: o['OutputValue'] for o in stack['Stacks'][0].get('Outputs', [])}
state_machine_arn = outputs.get('StateMachineArn')

# Get latest execution
executions = sfn.list_executions(
    stateMachineArn=state_machine_arn,
    maxResults=1
)

if executions.get('executions'):
    exec_arn = executions['executions'][0]['executionArn']
    print(f"Checking execution: {exec_arn}")
    
    # Get execution details
    exec_detail = sfn.describe_execution(executionArn=exec_arn)
    print(f"Status: {exec_detail['status']}")
    
    if exec_detail['status'] == 'FAILED':
        print(f"Error: {exec_detail.get('error', 'N/A')}")
        print(f"Cause: {exec_detail.get('cause', 'N/A')}")
    
    # Get execution history to find errors
    history = sfn.get_execution_history(
        executionArn=exec_arn,
        maxResults=100,
        reverseOrder=True
    )
    
    print("\nRecent Events (reverse order):")
    for event in history.get('events', [])[:20]:
        if 'executionFailedEventDetails' in event:
            print(f"\n[ERROR] Execution Failed:")
            print(f"  Error: {event['executionFailedEventDetails'].get('error', 'N/A')}")
            print(f"  Cause: {event['executionFailedEventDetails'].get('cause', 'N/A')}")
        elif 'stateEnteredEventDetails' in event:
            state_name = event['stateEnteredEventDetails']['name']
            print(f"[STATE] {state_name}")
        elif 'stateExitedEventDetails' in event:
            state_name = event['stateExitedEventDetails']['name']
            status = event['stateExitedEventDetails'].get('output', 'N/A')
            print(f"[EXIT] {state_name}")
        elif 'taskFailedEventDetails' in event:
            print(f"\n[TASK FAILED] {event['taskFailedEventDetails'].get('resource', 'N/A')}")
            print(f"  Error: {event['taskFailedEventDetails'].get('error', 'N/A')}")
            print(f"  Cause: {event['taskFailedEventDetails'].get('cause', 'N/A')}")

