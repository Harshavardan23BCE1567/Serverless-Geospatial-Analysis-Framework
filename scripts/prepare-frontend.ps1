# PowerShell Script to Prepare Frontend for Amplify Deployment
# This script updates the API URL and creates a zip file for Amplify

$ErrorActionPreference = "Stop"

Write-Host "=== Preparing Frontend for Amplify Deployment ===" -ForegroundColor Green

# Change to script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $scriptDir
$frontendDir = Join-Path $projectRoot "frontend"

Set-Location $projectRoot

# Get API Gateway URL from stack outputs
Write-Host "`nGetting API Gateway URL from stack..." -ForegroundColor Cyan
try {
    $apiUrl = aws cloudformation describe-stacks --stack-name SgafStack --query "Stacks[0].Outputs[?OutputKey=='ApiGatewayUrl'].OutputValue" --output text
    if (-not $apiUrl) {
        Write-Host "ERROR: Could not get API Gateway URL. Make sure the stack is deployed." -ForegroundColor Red
        Write-Host "You can manually update frontend/app.js with your API Gateway URL." -ForegroundColor Yellow
        exit 1
    }
    Write-Host "API Gateway URL: $apiUrl" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Failed to get API Gateway URL. Make sure AWS CLI is configured." -ForegroundColor Red
    Write-Host "You can manually update frontend/app.js with your API Gateway URL." -ForegroundColor Yellow
    $apiUrl = Read-Host "Enter your API Gateway URL (or press Enter to skip)"
    if (-not $apiUrl) {
        Write-Host "Skipping API URL update. Please update frontend/app.js manually." -ForegroundColor Yellow
        exit 0
    }
}

# Update app.js with API URL
Write-Host "`nUpdating frontend/app.js with API URL..." -ForegroundColor Cyan
$appJsPath = Join-Path $frontendDir "app.js"
if (Test-Path $appJsPath) {
    $appJsContent = Get-Content $appJsPath -Raw
    $appJsContent = $appJsContent -replace "const API_URL = 'YOUR_API_GATEWAY_URL';", "const API_URL = '$apiUrl';"
    $appJsContent = $appJsContent -replace "const API_URL = 'https://[^']+';", "const API_URL = '$apiUrl';"
    Set-Content $appJsPath -Value $appJsContent -NoNewline
    Write-Host "Updated app.js with API URL: $apiUrl" -ForegroundColor Green
} else {
    Write-Host "ERROR: frontend/app.js not found" -ForegroundColor Red
    exit 1
}

# Create zip file for Amplify
Write-Host "`nCreating zip file for Amplify deployment..." -ForegroundColor Cyan
$zipPath = Join-Path $projectRoot "frontend.zip"
if (Test-Path $zipPath) {
    Remove-Item $zipPath -Force
}

Set-Location $frontendDir
Compress-Archive -Path * -DestinationPath $zipPath -Force
Set-Location $projectRoot

Write-Host "`n=== Frontend Ready for Amplify Deployment ===" -ForegroundColor Green
Write-Host "Zip file created: $zipPath" -ForegroundColor Yellow
Write-Host "`nNext steps:" -ForegroundColor Cyan
Write-Host "1. Go to AWS Amplify Console: https://console.aws.amazon.com/amplify" -ForegroundColor White
Write-Host "2. Click 'New app' -> 'Host web app'" -ForegroundColor White
Write-Host "3. Choose 'Deploy without Git provider'" -ForegroundColor White
Write-Host "4. Upload: $zipPath" -ForegroundColor White
Write-Host "5. App name: sgaf-frontend" -ForegroundColor White
Write-Host "6. Click 'Save and deploy'" -ForegroundColor White
Write-Host "`nFrontend API URL: $apiUrl" -ForegroundColor Green

