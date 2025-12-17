# AutoPapers Server - API Documentation

## Overview

The AutoPapers Server provides a RESTful API for programmatic access to the badge/certificate generation system. All endpoints return JSON responses.

## Base URL

```
http://localhost:5000/api
```

## Authentication

Currently, the API does not require authentication. For production, consider adding authentication middleware.

## Response Format

All responses are JSON with the following structure:

**Success**:
```json
{
  "success": true,
  "data": {},
  "message": "Operation completed"
}
```

**Error**:
```json
{
  "error": "Error message describing what went wrong"
}
```

---

## Endpoints

### 1. Health Check

**Endpoint**: `GET /api/health`

**Description**: Check if the server is running and responsive.

**Response**:
```json
{
  "status": "ok",
  "service": "AutoPapers Server"
}
```

**Example**:
```bash
curl http://localhost:5000/api/health
```

---

### 2. Upload Excel File

**Endpoint**: `POST /api/upload-excel`

**Description**: Upload a participant list in Excel format (.xls).

**Parameters**:
- `file` (multipart/form-data, required): Excel file (.xls format)

**Request**:
```bash
curl -F "file=@participants.xls" http://localhost:5000/api/upload-excel
```

**Response** (Success):
```json
{
  "success": true,
  "filename": "participants.xls",
  "path": "/path/to/uploads/participants.xls"
}
```

**Errors**:
- `400`: No file provided or invalid format
- `500`: Server error during upload

**Notes**:
- File must be in .xls format (Microsoft Excel 1997-2003)
- Maximum file size: 100 MB (configurable)
- File is saved as `participants.xls` (overwrites previous)

---

### 3. Upload PowerPoint Template

**Endpoint**: `POST /api/upload-template`

**Description**: Upload a PowerPoint template (.pptx).

**Parameters**:
- `file` (multipart/form-data, required): PowerPoint file (.pptx format)

**Request**:
```bash
curl -F "file=@template.pptx" http://localhost:5000/api/upload-template
```

**Response** (Success):
```json
{
  "success": true,
  "filename": "template.pptx",
  "path": "/path/to/uploads/template.pptx"
}
```

**Errors**:
- `400`: No file provided or invalid format
- `500`: Server error during upload

**Notes**:
- File must be in .pptx format (Microsoft PowerPoint 2007+)
- File is saved as `template.pptx` (overwrites previous)

---

### 4. Get Available Classes

**Endpoint**: `GET /api/classes`

**Description**: Retrieve list of all classes from the uploaded Excel file.

**Request**:
```bash
curl http://localhost:5000/api/classes
```

**Response** (Success):
```json
{
  "classes": ["10A", "10B", "11A", "11B"]
}
```

**Errors**:
- `400`: Excel file not uploaded
- `500`: Error reading Excel file

**Notes**:
- Classes are extracted from the last column of the Excel file
- Returns empty array if no classes found

---

### 5. Get Available Slides

**Endpoint**: `GET /api/slides`

**Description**: Get the number of slides in the uploaded template and list of available slide numbers.

**Request**:
```bash
curl http://localhost:5000/api/slides
```

**Response** (Success):
```json
{
  "slides": [1, 2, 3, 4],
  "count": 4
}
```

**Errors**:
- `400`: Template file not uploaded
- `500`: Error reading template file

**Notes**:
- Slide numbers are 1-indexed
- Select slide number to use as badge/certificate template

---

### 6. Generate Badges/Certificates

**Endpoint**: `POST /api/generate`

**Description**: Generate badges or certificates based on uploaded files and configuration.

**Request Body** (JSON):
```json
{
  "slide_number": 1,
  "all_classes": false,
  "class": "10A"
}
```

**Parameters**:
- `slide_number` (integer, required): Which slide in template to use (1-indexed)
- `all_classes` (boolean, optional): If true, generate for all classes. Default: false
- `class` (string, optional): If all_classes is false, name of class to generate for

**Request Example**:
```bash
curl -X POST http://localhost:5000/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "slide_number": 1,
    "all_classes": false,
    "class": "10A"
  }'
```

**Response** (Success):
```json
{
  "success": true,
  "filename": "result_10A.pptx",
  "message": "Generated 25 badges successfully"
}
```

**Errors**:
- `400`: Missing required parameters or Excel/template not uploaded
- `500`: Error during generation

**Notes**:
- Files must be uploaded first using `/upload-excel` and `/upload-template`
- Either `all_classes` or `class` must be provided
- Processing time depends on number of participants
- Result is saved in `results/` folder

**Placeholder Replacements** (in template):
- `{F}` → First name (Фамилия)
- `{I}` → Middle name/patronymic (Имя)
- `{O}` → Last name (Отчество)
- `{YE}` → Current year
- `{POL}` → Gender marker ('а' for female, empty for male)
- `{WISHES}` → Wishes/additional field (4th column in Excel)

**Excel Format Expected**:
```
Column 1: First Name
Column 2: Middle Name/Patronymic
Column 3: Last Name
Column 4: Class (or Wishes)
```

---

### 7. List Generated Results

**Endpoint**: `GET /api/results`

**Description**: List all generated presentation files available for download.

**Request**:
```bash
curl http://localhost:5000/api/results
```

**Response** (Success):
```json
{
  "files": [
    {
      "filename": "result_10A.pptx",
      "size": 2048576,
      "download_url": "/api/download/result_10A.pptx"
    },
    {
      "filename": "result_all.pptx",
      "size": 5242880,
      "download_url": "/api/download/result_all.pptx"
    }
  ]
}
```

**Errors**:
- `500`: Server error

**Notes**:
- Size is in bytes
- Empty array if no files generated yet

---

### 8. Download Generated File

**Endpoint**: `GET /api/download/<filename>`

**Description**: Download a generated presentation file.

**URL Parameters**:
- `filename` (string, required): Name of file to download

**Request**:
```bash
curl http://localhost:5000/api/download/result_10A.pptx -o result_10A.pptx
```

**Response**:
- Binary PowerPoint file (application/octet-stream)

**Errors**:
- `404`: File not found
- `500`: Server error

**Notes**:
- File is returned as attachment (prompts download)
- Browser will save with original filename

---

### 9. Cleanup All Files

**Endpoint**: `POST /api/cleanup`

**Description**: Delete all uploaded files and generated results.

**Request**:
```bash
curl -X POST http://localhost:5000/api/cleanup
```

**Response** (Success):
```json
{
  "success": true,
  "message": "Cleanup completed"
}
```

**Errors**:
- `500`: Error during cleanup

**Notes**:
- Permanently deletes all files in `uploads/` and `results/`
- Cannot be undone
- Useful for resetting state

---

## Error Codes

| Code | Meaning | Example |
|------|---------|---------|
| 200 | OK | Successful request |
| 400 | Bad Request | Missing parameters, invalid file type |
| 404 | Not Found | Requested file doesn't exist |
| 500 | Server Error | Unexpected server error |

---

## Rate Limiting

Currently not implemented. For production, consider adding rate limiting:

```python
from flask_limiter import Limiter

limiter = Limiter(app, key_func=lambda: request.remote_addr)

@app.route('/api/generate')
@limiter.limit("5 per minute")
def generate_badges():
    # ...
```

---

## CORS Policy

CORS is enabled for all origins. For production, restrict to your domain:

```python
CORS(app, origins=["https://yourdomain.com"])
```

---

## Example Workflow

### Complete API Usage Flow

```bash
#!/bin/bash

BASE_URL="http://localhost:5000/api"

# 1. Check server health
echo "1. Checking server health..."
curl "$BASE_URL/health"
echo ""

# 2. Upload Excel file
echo "2. Uploading Excel file..."
curl -F "file=@participants.xls" "$BASE_URL/upload-excel"
echo ""

# 3. Upload Template
echo "3. Uploading template..."
curl -F "file=@template.pptx" "$BASE_URL/upload-template"
echo ""

# 4. Get available classes
echo "4. Getting available classes..."
CLASSES=$(curl "$BASE_URL/classes")
echo "$CLASSES"
echo ""

# 5. Get available slides
echo "5. Getting available slides..."
SLIDES=$(curl "$BASE_URL/slides")
echo "$SLIDES"
echo ""

# 6. Generate badges for class 10A
echo "6. Generating badges for class 10A..."
curl -X POST "$BASE_URL/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "slide_number": 1,
    "all_classes": false,
    "class": "10A"
  }'
echo ""

# 7. List results
echo "7. Listing generated files..."
curl "$BASE_URL/results"
echo ""

# 8. Download result
echo "8. Downloading result..."
curl "$BASE_URL/download/result_10A.pptx" -o result_10A.pptx
```

---

## Integration Examples

### Python

```python
import requests
import json

BASE_URL = "http://localhost:5000/api"

# Upload files
with open('participants.xls', 'rb') as f:
    requests.post(f"{BASE_URL}/upload-excel", files={'file': f})

with open('template.pptx', 'rb') as f:
    requests.post(f"{BASE_URL}/upload-template", files={'file': f})

# Generate badges
response = requests.post(f"{BASE_URL}/generate", json={
    "slide_number": 1,
    "all_classes": False,
    "class": "10A"
})

print(response.json())

# Download
result = requests.get(f"{BASE_URL}/download/result_10A.pptx")
with open('result.pptx', 'wb') as f:
    f.write(result.content)
```

### JavaScript (Node.js)

```javascript
const FormData = require('form-data');
const fs = require('fs');
const axios = require('axios');

const BASE_URL = 'http://localhost:5000/api';

async function generateBadges() {
  // Upload files
  const excelForm = new FormData();
  excelForm.append('file', fs.createReadStream('participants.xls'));
  await axios.post(`${BASE_URL}/upload-excel`, excelForm);

  // Generate
  const response = await axios.post(`${BASE_URL}/generate`, {
    slide_number: 1,
    all_classes: false,
    class: '10A'
  });

  console.log(response.data);
}

generateBadges();
```

### cURL (Command Line)

```bash
# Check health
curl http://localhost:5000/api/health

# Upload files
curl -F "file=@participants.xls" http://localhost:5000/api/upload-excel
curl -F "file=@template.pptx" http://localhost:5000/api/upload-template

# Generate
curl -X POST http://localhost:5000/api/generate \
  -H "Content-Type: application/json" \
  -d '{"slide_number":1,"all_classes":false,"class":"10A"}'

# Download
curl http://localhost:5000/api/download/result_10A.pptx -o result.pptx
```

---

## Best Practices

1. **Always check health first**: Verify server is running before making requests
2. **Handle errors properly**: Check for error responses and handle gracefully
3. **Use appropriate content types**: Set `Content-Type: application/json` for JSON
4. **Implement retry logic**: Network requests can fail temporarily
5. **Validate input**: Check file formats before uploading
6. **Clean up regularly**: Call `/cleanup` to remove old files
7. **Monitor performance**: Track generation times for your data

---

## Limits & Constraints

| Item | Limit | Notes |
|------|-------|-------|
| Max file size | 100 MB | Configurable in app.py |
| Max participants | ~5000 | Depends on system RAM |
| Max classes | 100 | Limited by Excel |
| Max slides | 999 | Limited by PowerPoint |
| Concurrent uploads | 1 | Each overwrites previous |
| Result files kept | Unlimited | Until cleanup called |

---

## Changelog

### v1.0 (Initial Release)
- Basic upload endpoints
- Class and slide retrieval
- Badge generation
- File downloads
- Web interface
- Full API documentation

---

## Support

For issues or questions:
1. Check README.md for general information
2. Check QUICKSTART.md for setup help
3. Check DEPLOYMENT.md for hosting options
4. Review error messages in server logs

---

Last Updated: December 2025
