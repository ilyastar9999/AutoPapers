# AutoPapers Flask Server

Flask-based web server for the AutoPapers badge and certificate generation system.

## Features

- **Web Interface**: Modern, responsive UI for uploading and generating badges
- **RESTful API**: Complete API endpoints for programmatic access
- **File Upload**: Support for Excel (.xls) participant lists and PowerPoint (.pptx) templates
- **Batch Processing**: Generate badges for individual classes or all classes at once
- **Download Results**: Download generated presentations directly from the browser

## Installation

### Prerequisites

- Python 3.7+
- pip (Python package manager)

### Setup

1. Install required dependencies:

```bash
pip install -r requirements.txt
```

## Running the Server

### Development Mode

```bash
python app.py
```

The server will start on `http://localhost:5000`

### Production Mode

For production deployment, use a WSGI server like Gunicorn:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## API Endpoints

### Health Check
- **GET** `/api/health` - Check server status

### File Management
- **POST** `/api/upload-excel` - Upload participants Excel file
- **POST** `/api/upload-template` - Upload PowerPoint template
- **POST** `/api/cleanup` - Clear all uploaded files and results

### Data Retrieval
- **GET** `/api/classes` - Get list of available classes from Excel
- **GET** `/api/slides` - Get number of slides in template
- **GET** `/api/results` - List all generated files

### Generation
- **POST** `/api/generate` - Generate badges/certificates
  - Parameters:
    - `slide_number` (int, required): Slide number to use as template
    - `all_classes` (bool, optional): Generate for all classes
    - `class` (string, optional): Specific class name if not using all_classes

### Downloads
- **GET** `/api/download/<filename>` - Download a generated file

## Web Interface

Access the web interface at `http://localhost:5000`

### Workflow

1. **Upload Files**
   - Select Excel file (.xls) with participant list
   - Select PowerPoint template (.pptx)

2. **Configure Settings**
   - Choose a class or select "All Classes"
   - Select the slide template number

3. **Generate Badges**
   - Click "Generate Badges" button
   - Wait for generation to complete

4. **Download Results**
   - Download generated PowerPoint file
   - Multiple files can be generated and stored

## Directory Structure

```
server/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── templates/
│   └── index.html        # Web interface
├── static/
│   ├── style.css         # Stylesheet
│   └── script.js         # Frontend JavaScript
├── uploads/              # Temporary uploaded files
└── results/              # Generated presentation files
```

## Configuration

### Max File Size
Default: 100 MB

To change, edit `app.py`:
```python
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB
```

### Server Port
Default: 5000

To change, edit the last line in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=8000)
```

## Error Handling

The server includes comprehensive error handling:
- File validation (format and size)
- Missing file checks
- Excel/PowerPoint format validation
- JSON error responses

## Notes

- Uploaded files are stored temporarily in `uploads/` folder
- Generated presentations are stored in `results/` folder
- Use the "Clear All Files" button to clean up old files
- The server maintains CORS support for cross-origin requests

## Troubleshooting

### "xlrd" ImportError
Make sure xlrd 2.0.1 is installed. Older versions may have compatibility issues.

### PowerPoint Generation Error
Ensure the template file is a valid .pptx file and contains the slide you're trying to use.

### File Size Limits
If you get a 413 error, the file is too large. Increase `MAX_CONTENT_LENGTH` in app.py.

## License

Same as parent AutoPapers project
