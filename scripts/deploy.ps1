# PowerShell Deployment Script for Windows
# This script deploys the SGAF stack to AWS

$ErrorActionPreference = "Stop"

# Set AWS credentials and region
$env:CDK_DEFAULT_ACCOUNT = if ($env:CDK_DEFAULT_ACCOUNT) { $env:CDK_DEFAULT_ACCOUNT } else { "841722555450" }
$env:CDK_DEFAULT_REGION = if ($env:CDK_DEFAULT_REGION) { $env:CDK_DEFAULT_REGION } else { "us-east-1" }

Write-Host "=== SGAF Deployment Script ===" -ForegroundColor Green
Write-Host "Region: $env:CDK_DEFAULT_REGION" -ForegroundColor Yellow

# Check if AWS CLI is installed
if (-not (Get-Command aws -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: AWS CLI is not installed. Please install it first." -ForegroundColor Red
    exit 1
}

# Check if Python is installed
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: Python is not installed. Please install Python 3.12+ first." -ForegroundColor Red
    exit 1
}

# Check if Node.js is installed
if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: Node.js is not installed. Please install Node.js 18+ first." -ForegroundColor Red
    exit 1
}

# Change to script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $scriptDir
Set-Location $projectRoot

Write-Host "`nInstalling Python dependencies..." -ForegroundColor Cyan
python -m pip install --upgrade pip --quiet
python -m pip install -r requirements.txt --quiet

# Check if CDK is installed
$cdkCmd = "cdk"
if (-not (Get-Command cdk -ErrorAction SilentlyContinue)) {
    Write-Host "CDK not found globally, using npx..." -ForegroundColor Yellow
    $cdkCmd = "npx --yes aws-cdk@2"
}

Write-Host "`nBootstrapping CDK (if needed)..." -ForegroundColor Cyan
if ($env:CDK_DEFAULT_ACCOUNT) {
    & $cdkCmd bootstrap "aws://$env:CDK_DEFAULT_ACCOUNT/$env:CDK_DEFAULT_REGION" 2>&1 | Out-Null
} else {
    Write-Host "WARNING: CDK_DEFAULT_ACCOUNT not set. CDK will use your AWS profile." -ForegroundColor Yellow
    & $cdkCmd bootstrap 2>&1 | Out-Null
}

Write-Host "`nDeploying CDK stack..." -ForegroundColor Cyan
& $cdkCmd deploy --require-approval never

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n=== Deployment Successful! ===" -ForegroundColor Green
    Write-Host "`nGetting stack outputs..." -ForegroundColor Cyan
    
    # Get stack outputs
    $outputs = aws cloudformation describe-stacks --stack-name SgafStack --query "Stacks[0].Outputs" --output json | ConvertFrom-Json
    
    Write-Host "`nStack Outputs:" -ForegroundColor Green
    foreach ($output in $outputs) {
        Write-Host "  $($output.OutputKey): $($output.OutputValue)" -ForegroundColor Yellow
    }
    
    # Get API Gateway URL
    $apiUrl = ($outputs | Where-Object { $_.OutputKey -eq "ApiGatewayUrl" }).OutputValue
    if ($apiUrl) {
        Write-Host "`nAPI Gateway URL: $apiUrl" -ForegroundColor Green
        Write-Host "`nNext steps:" -ForegroundColor Cyan
        Write-Host "1. Update frontend/app.js with API_URL = '$apiUrl'" -ForegroundColor White
        Write-Host "2. Deploy frontend to AWS Amplify (see amplify-deploy.ps1)" -ForegroundColor White
        Write-Host "3. Check SNS email subscription and confirm" -ForegroundColor White
    }
} else {
    Write-Host "`n=== Deployment Failed ===" -ForegroundColor Red
    exit 1
}

