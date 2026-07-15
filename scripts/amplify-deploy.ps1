# PowerShell Script to Deploy Frontend to AWS Amplify
# This script sets up AWS Amplify hosting for the frontend

$ErrorActionPreference = "Stop"

Write-Host "=== AWS Amplify Frontend Deployment ===" -ForegroundColor Green

# Change to script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $scriptDir
$frontendDir = Join-Path $projectRoot "frontend"

Set-Location $frontendDir

# Get API Gateway URL from stack outputs
Write-Host "`nGetting API Gateway URL from stack..." -ForegroundColor Cyan
try {
    $apiUrl = aws cloudformation describe-stacks --stack-name SgafStack --query "Stacks[0].Outputs[?OutputKey=='ApiGatewayUrl'].OutputValue" --output text
    if (-not $apiUrl) {
        Write-Host "ERROR: Could not get API Gateway URL. Make sure the stack is deployed." -ForegroundColor Red
        exit 1
    }
    Write-Host "API Gateway URL: $apiUrl" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Failed to get API Gateway URL. Make sure AWS CLI is configured." -ForegroundColor Red
    exit 1
}

# Update app.js with API URL
Write-Host "`nUpdating frontend/app.js with API URL..." -ForegroundColor Cyan
$appJsPath = Join-Path $frontendDir "app.js"
$appJsContent = Get-Content $appJsPath -Raw
$appJsContent = $appJsContent -replace "const API_URL = 'YOUR_API_GATEWAY_URL';", "const API_URL = '$apiUrl';"
Set-Content $appJsPath -Value $appJsContent -NoNewline
Write-Host "Updated app.js" -ForegroundColor Green

# Check if Amplify CLI is installed
if (-not (Get-Command amplify -ErrorAction SilentlyContinue)) {
    Write-Host "`nAmplify CLI not found. Installing..." -ForegroundColor Yellow
    npm install -g @aws-amplify/cli
}

Write-Host "`n=== Amplify Deployment Options ===" -ForegroundColor Cyan
Write-Host "`nOption 1: Deploy via AWS Console (Recommended for first time)" -ForegroundColor Yellow
Write-Host "1. Go to AWS Amplify Console: https://console.aws.amazon.com/amplify" -ForegroundColor White
Write-Host "2. Click 'New app' -> 'Host web app'" -ForegroundColor White
Write-Host "3. Choose 'Deploy without Git provider'" -ForegroundColor White
Write-Host "4. Upload the frontend folder as a zip file" -ForegroundColor White
Write-Host "5. App name: sgaf-frontend" -ForegroundColor White
Write-Host "6. Click 'Save and deploy'" -ForegroundColor White

Write-Host "`nOption 2: Deploy via Amplify CLI" -ForegroundColor Yellow
Write-Host "1. Run: amplify init" -ForegroundColor White
Write-Host "2. Run: amplify add hosting" -ForegroundColor White
Write-Host "3. Run: amplify publish" -ForegroundColor White

Write-Host "`nOption 3: Use S3 Static Website Hosting (Free Tier)" -ForegroundColor Yellow
Write-Host "See s3-static-hosting.ps1 for S3 deployment" -ForegroundColor White

Write-Host "`nFor now, the frontend files are ready in: $frontendDir" -ForegroundColor Green
Write-Host "API URL has been updated to: $apiUrl" -ForegroundColor Green

