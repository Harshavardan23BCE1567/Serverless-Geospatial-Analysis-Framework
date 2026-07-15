# PowerShell Test Script for SGAF
# Tests the deployed stack by uploading a file and checking results

$ErrorActionPreference = "Stop"

Write-Host "=== SGAF Test Script ===" -ForegroundColor Green

# Change to script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $scriptDir
$sampleFile = Join-Path $projectRoot "sample" "demo.geojson"

if (-not (Test-Path $sampleFile)) {
    Write-Host "ERROR: Sample file not found: $sampleFile" -ForegroundColor Red
    exit 1
}

# Get API Gateway URL from stack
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

# Generate dataset ID
$datasetId = "test-$(Get-Date -Format 'yyyyMMddHHmmss')"
Write-Host "`nDataset ID: $datasetId" -ForegroundColor Yellow

# Read and encode file
Write-Host "Reading sample file..." -ForegroundColor Cyan
$fileBytes = [System.IO.File]::ReadAllBytes($sampleFile)
$fileContent = [Convert]::ToBase64String($fileBytes)
$fileName = Split-Path -Leaf $sampleFile

# Prepare upload request
$body = @{
    datasetId = $datasetId
    fileName = $fileName
    fileType = "geojson"
    fileContent = $fileContent
} | ConvertTo-Json

Write-Host "`nUploading file..." -ForegroundColor Cyan
try {
    $response = Invoke-RestMethod -Uri "$apiUrl/upload" -Method POST -Body $body -ContentType "application/json"
    Write-Host "Upload successful!" -ForegroundColor Green
    Write-Host "Response: $($response | ConvertTo-Json)" -ForegroundColor Yellow
} catch {
    Write-Host "ERROR: Upload failed: $_" -ForegroundColor Red
    exit 1
}

# Wait a bit for processing to start
Write-Host "`nWaiting 5 seconds for processing to start..." -ForegroundColor Cyan
Start-Sleep -Seconds 5

# Check status
Write-Host "`nChecking job status..." -ForegroundColor Cyan
$maxAttempts = 20
$attempt = 0

while ($attempt -lt $maxAttempts) {
    try {
        $statusResponse = Invoke-RestMethod -Uri "$apiUrl/status/$datasetId" -Method GET
        $status = $statusResponse.status
        Write-Host "Status: $status" -ForegroundColor Yellow
        
        if ($status -eq "COMPLETED") {
            Write-Host "`n=== Job Completed Successfully! ===" -ForegroundColor Green
            Write-Host "Results: $($statusResponse.result | ConvertTo-Json -Depth 10)" -ForegroundColor Cyan
            
            # Get output bucket and check manifest
            Write-Host "`nChecking output manifest..." -ForegroundColor Cyan
            $outputBucket = aws cloudformation describe-stacks --stack-name SgafStack --query "Stacks[0].Outputs[?OutputKey=='OutputBucketName'].OutputValue" --output text
            $manifestKey = "$datasetId/manifest.json"
            
            Write-Host "Output Bucket: $outputBucket" -ForegroundColor Yellow
            Write-Host "Manifest Key: $manifestKey" -ForegroundColor Yellow
            
            # Check if manifest exists
            $manifestExists = aws s3 ls "s3://$outputBucket/$manifestKey" 2>&1
            if ($LASTEXITCODE -eq 0) {
                Write-Host "Manifest file exists in S3!" -ForegroundColor Green
                aws s3 cp "s3://$outputBucket/$manifestKey" - | ConvertFrom-Json | ConvertTo-Json -Depth 10
            } else {
                Write-Host "Warning: Manifest file not found yet." -ForegroundColor Yellow
            }
            
            break
        } elseif ($status -eq "FAILED") {
            Write-Host "`n=== Job Failed ===" -ForegroundColor Red
            Write-Host "Error: $($statusResponse.error)" -ForegroundColor Red
            exit 1
        } else {
            $attempt++
            Write-Host "Waiting 3 seconds... (attempt $attempt/$maxAttempts)" -ForegroundColor Gray
            Start-Sleep -Seconds 3
        }
    } catch {
        Write-Host "Error checking status: $_" -ForegroundColor Red
        $attempt++
        Start-Sleep -Seconds 3
    }
}

if ($attempt -ge $maxAttempts) {
    Write-Host "`nTimeout waiting for job to complete." -ForegroundColor Yellow
    Write-Host "Check the Step Functions console for execution status." -ForegroundColor Yellow
}

Write-Host "`n=== Test Complete ===" -ForegroundColor Green
Write-Host "Dataset ID: $datasetId" -ForegroundColor Yellow
Write-Host "Check Step Functions console for execution details." -ForegroundColor Cyan
Write-Host "Check CloudWatch dashboard for metrics." -ForegroundColor Cyan

