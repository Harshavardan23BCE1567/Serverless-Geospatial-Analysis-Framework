# PowerShell Script to Deploy Frontend to S3 Static Website Hosting
# This is a free-tier alternative to Amplify

$ErrorActionPreference = "Stop"

Write-Host "=== S3 Static Website Hosting Deployment ===" -ForegroundColor Green

# Change to script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $scriptDir
$frontendDir = Join-Path $projectRoot "frontend"

# Get API Gateway URL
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

# Create S3 bucket for hosting
$bucketName = "sgaf-frontend-$(Get-Random -Minimum 1000 -Maximum 9999)"
Write-Host "`nCreating S3 bucket: $bucketName" -ForegroundColor Cyan

aws s3 mb "s3://$bucketName" --region us-east-1

# Enable static website hosting
Write-Host "Enabling static website hosting..." -ForegroundColor Cyan
$websiteConfig = @{
    IndexDocument = @{Suffix = "index.html"}
    ErrorDocument = @{Key = "index.html"}
} | ConvertTo-Json

aws s3 website "s3://$bucketName" --index-document index.html --error-document index.html

# Upload frontend files
Write-Host "Uploading frontend files..." -ForegroundColor Cyan
aws s3 sync $frontendDir "s3://$bucketName" --delete --exclude "*.ps1"

# Set bucket policy for public read
Write-Host "Setting bucket policy for public read access..." -ForegroundColor Cyan
$bucketPolicy = @{
    Version = "2012-10-17"
    Statement = @(
        @{
            Sid = "PublicReadGetObject"
            Effect = "Allow"
            Principal = "*"
            Action = "s3:GetObject"
            Resource = "s3://$bucketName/*"
        }
    )
} | ConvertTo-Json -Compress

$bucketPolicy | Out-File -FilePath "$env:TEMP\bucket-policy.json" -Encoding utf8
aws s3api put-bucket-policy --bucket $bucketName --policy "file://$env:TEMP\bucket-policy.json"

# Block public access settings (needs to allow public reads)
Write-Host "Configuring public access settings..." -ForegroundColor Cyan
aws s3api put-public-access-block --bucket $bucketName --public-access-block-configuration "BlockPublicAcls=false,IgnorePublicAcls=false,BlockPublicPolicy=false,RestrictPublicBuckets=false"

# Get website URL
$region = aws configure get region
$websiteUrl = "http://$bucketName.s3-website-$region.amazonaws.com"
# For us-east-1, it's slightly different
if ($region -eq "us-east-1") {
    $websiteUrl = "http://$bucketName.s3-website.us-east-1.amazonaws.com"
}

Write-Host "`n=== Deployment Complete! ===" -ForegroundColor Green
Write-Host "Website URL: $websiteUrl" -ForegroundColor Yellow
Write-Host "`nNote: The website may take a few minutes to be accessible." -ForegroundColor Cyan
Write-Host "If you see 403 Forbidden, check bucket policies and CORS settings." -ForegroundColor Cyan

# Clean up temp file
Remove-Item "$env:TEMP\bucket-policy.json" -ErrorAction SilentlyContinue

