#!/usr/bin/env python3
"""
Deploy frontend to AWS Amplify
"""
import boto3
import os
import json
import zipfile
import shutil
from pathlib import Path

os.environ['AWS_ACCESS_KEY_ID'] = 'REPLACE_WITH_AWS_ACCESS_KEY_ID'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'JQ9emra8+usA6ZoYgHUAs9sKhijLyKRRTL9P9hq2'
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

cf = boto3.client('cloudformation')
apigateway = boto3.client('apigateway')

print("=" * 80)
print("Frontend Deployment to AWS Amplify")
print("=" * 80)

# Get API Gateway URL
print("\n[1/3] Getting API Gateway URL...")
try:
    # Try from stack outputs
    stack = cf.describe_stacks(StackName='SgafStack')
    outputs = {o['OutputKey']: o['OutputValue'] for o in stack['Stacks'][0].get('Outputs', [])}
    api_url = outputs.get('ApiGatewayUrl')
    
    if not api_url:
        # Try to find API Gateway directly
        apis = apigateway.get_rest_apis()
        for api in apis['items']:
            if 'SGAF' in api['name'] or 'Sgaf' in api['name']:
                api_id = api['id']
                stages = apigateway.get_stages(restApiId=api_id)
                stage_name = 'prod' if 'prod' in [s['stageName'] for s in stages.get('item', [])] else stages['item'][0]['stageName'] if stages.get('item') else 'prod'
                api_url = f"https://{api_id}.execute-api.us-east-1.amazonaws.com/{stage_name}"
                break
    
    if api_url:
        print(f"   API Gateway URL: {api_url}")
    else:
        print("   [WARNING] API Gateway URL not found")
        api_url = input("   Please enter API Gateway URL (or press Enter to skip): ").strip()
        if not api_url:
            print("   [WARNING] Skipping API URL update")
            api_url = None
except Exception as e:
    print(f"   ERROR: {e}")
    api_url = None

# Update frontend/app.js
if api_url:
    print("\n[2/3] Updating frontend/app.js with API URL...")
    try:
        frontend_dir = Path("frontend")
        app_js = frontend_dir / "app.js"
        
        if app_js.exists():
            content = app_js.read_text(encoding='utf-8')
            # Replace API URL
            content = content.replace("const API_URL = 'YOUR_API_GATEWAY_URL';", f"const API_URL = '{api_url}';")
            # Also replace any existing API URL
            import re
            content = re.sub(r"const API_URL = 'https://[^']+';", f"const API_URL = '{api_url}';", content)
            app_js.write_text(content, encoding='utf-8')
            print(f"   [OK] Updated app.js with API URL: {api_url}")
        else:
            print(f"   [WARNING] app.js not found: {app_js}")
    except Exception as e:
        print(f"   ERROR: {e}")

# Create zip file for Amplify
print("\n[3/3] Creating zip file for Amplify...")
try:
    frontend_dir = Path("frontend")
    zip_path = Path("frontend.zip")
    
    if zip_path.exists():
        zip_path.unlink()
    
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file in frontend_dir.rglob('*'):
            if file.is_file() and file.name != '.gitkeep':
                arcname = file.relative_to(frontend_dir)
                zipf.write(file, arcname)
    
    print(f"   [OK] Zip file created: {zip_path.absolute()}")
    print(f"   Size: {zip_path.stat().st_size / 1024:.2f} KB")
except Exception as e:
    print(f"   ERROR: {e}")

print("\n" + "=" * 80)
print("Frontend Ready for Deployment")
print("=" * 80)
print("\nNext Steps:")
print("1. Go to AWS Amplify Console: https://console.aws.amazon.com/amplify")
print("2. Click 'New app' -> 'Host web app'")
print("3. Choose 'Deploy without Git provider'")
print(f"4. Upload: {Path('frontend.zip').absolute()}")
print("5. App name: sgaf-frontend")
print("6. Click 'Save and deploy'")
if api_url:
    print(f"\nAPI URL: {api_url}")
else:
    print("\n[WARNING] API URL not set. Please update frontend/app.js manually.")
print("=" * 80)

