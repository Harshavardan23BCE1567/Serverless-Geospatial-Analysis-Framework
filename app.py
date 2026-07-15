#!/usr/bin/env python3
import aws_cdk as cdk
from sgaf.stack import SgafStack
import os

app = cdk.App()

# Get account and region from environment or use defaults
account = os.environ.get("CDK_DEFAULT_ACCOUNT") or "841722555450"
region = os.environ.get("CDK_DEFAULT_REGION") or "us-east-1"

# Use specified account and region
env = cdk.Environment(account=account, region=region)
SgafStack(app, "SgafStack", env=env)

app.synth()

