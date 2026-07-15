# Quick Start: Viewing and Verifying JSON Outputs

## Quick Answers

### 1. How to View JSON Image/Output Files

**Option A: Using the Python script (Easiest)**
```bash
# List all available datasets
python3 scripts/view_output.py

# View a specific manifest
python3 scripts/view_output.py <dataset-id>

# View and verify
python3 scripts/view_output.py --verify <dataset-id>
```

**Option B: Using AWS CLI**
```bash
# Get output bucket
OUTPUT_BUCKET=$(aws cloudformation describe-stacks --stack-name SgafStack \
  --query "Stacks[0].Outputs[?OutputKey=='OutputBucketName'].OutputValue" \
  --output text)

# View manifest
aws s3 cp s3://${OUTPUT_BUCKET}/<dataset-id>/manifest.json - | python3 -m json.tool
```

**Option C: AWS Console**
- Go to S3 → Your Output Bucket → Browse by dataset ID → Open `manifest.json`

### 2. What Processing Has Been Done

**Pipeline Flow:**
```
Input GeoJSON → [Ingest] → [Process × 3 tiles] → [Aggregate] → Output manifest.json
```

**Processing Steps:**
1. **Ingest**: Validates file size, extracts dataset ID, creates 3 work items (tiles 0, 1, 2)
2. **Process** (per tile): 
   - Calculates bounding box: `bbox = [0.001*(tile+1), 0.001*(tile+1), 0.001*(tile+2), 0.001*(tile+2)]`
   - Calculates area: `area = (maxx - minx) * (maxy - miny) = 0.000001`
3. **Aggregate**: Combines all 3 tile results, sums total area, writes `manifest.json`

**Example Output Structure:**
```json
{
  "tiles": [
    {"tile": 0, "area": 0.000001, "status": "ok"},
    {"tile": 1, "area": 0.000001, "status": "ok"},
    {"tile": 2, "area": 0.000001, "status": "ok"}
  ],
  "ok": true,
  "total_area": 0.000003
}
```

### 3. How to Check Input/Output Correctness

**Quick Verification:**
```bash
# Verify output manifest
./scripts/verify.sh <dataset-id>

# Or use Python script
python3 scripts/view_output.py --verify <dataset-id>
```

**Manual Checks:**
1. **Input**: Check `sample/demo.geojson` is valid GeoJSON
2. **Upload**: Verify file exists in S3 input bucket
3. **Execution**: Check Step Functions execution status
4. **Output**: Verify `manifest.json` has correct structure and values

**Expected Values:**
- 3 tiles (tiles 0, 1, 2)
- Each tile area = 0.000001
- Total area = 0.000003
- All tiles status = "ok"
- `ok` field = true

## Files Created

- `GUIDE.md` - Comprehensive guide with all details
- `scripts/view_output.py` - Python tool to view/verify outputs
- `scripts/verify.sh` - Bash script for verification

## Example Workflow

```bash
# 1. Run a test
./scripts/test.sh

# 2. Note the dataset ID from output (e.g., demo-1234567890)

# 3. View the output
python3 scripts/view_output.py demo-1234567890

# 4. Verify correctness
python3 scripts/view_output.py --verify demo-1234567890
```

For more details, see `GUIDE.md`.




