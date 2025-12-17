# AutoPapers Server - Quick Start Guide

## What is this?

This is a Flask-based web server version of the AutoPapers badge/certificate generator. Instead of using the desktop GUI, you can now:

- Access the application from a web browser
- Use it on multiple computers on a network
- Integrate it with other applications via REST API
- Run it as a web service

## Quick Start (Windows)

1. **Open Command Prompt** in the `server` folder

2. **Run the startup script**:
   ```
   run.bat
   ```

3. **Open your browser** and go to:
   ```
   http://localhost:5000
   ```

4. **Use the web interface** to:
   - Upload your Excel file (.xls)
   - Upload your PowerPoint template (.pptx)
   - Select a class and slide template
   - Generate badges

## Quick Start (Linux/macOS)

1. **Open Terminal** in the `server` folder

2. **Run the startup script**:
   ```bash
   bash run.sh
   ```

3. **Open your browser** and go to:
   ```
   http://localhost:5000
   ```

## File Format Requirements

- **Participants List**: `.xls` format (Microsoft Excel 1997-2003)
- **Template**: `.pptx` format (Microsoft PowerPoint 2007+)

## How It Works

### 1. Upload Files
- Excel file containing participant data (columns: First Name, Last Name, Patronymic, Class)
- PowerPoint template with placeholders

### 2. Configure
- Select which class to generate for (or all classes)
- Choose which slide in the template contains the badge/certificate design

### 3. Generate
- Click "Generate Badges" to create the presentation
- The server will fill in names using the Excel data

### 4. Download
- Download the generated PowerPoint file
- You can generate multiple times for different configurations

## API Usage

For programmatic access, use the REST API:

```bash
# Upload Excel
curl -F "file=@participants.xls" http://localhost:5000/api/upload-excel

# Upload Template
curl -F "file=@template.pptx" http://localhost:5000/api/upload-template

# Get available classes
curl http://localhost:5000/api/classes

# Get slides count
curl http://localhost:5000/api/slides

# Generate badges
curl -X POST http://localhost:5000/api/generate \
  -H "Content-Type: application/json" \
  -d '{"slide_number": 1, "all_classes": false, "class": "10A"}'

# Download result
curl http://localhost:5000/api/download/result_10A.pptx -o result.pptx
```

## Placeholders in Template

The following placeholders in your PowerPoint template will be replaced:

- `{F}` - First name (Фамилия)
- `{I}` - Patronymic (Имя)
- `{O}` - Last name (Отчество)
- `{YE}` - Current year
- `{POL}` - Grammatical gender (adds 'а' for females)
- `{WISHES}` - Additional field (4th column in Excel)

Example: "Дипломом награждается {F} {I} {O}" becomes "Дипломом награждается Иванов Иван Иванович"

## Troubleshooting

### Port Already in Use
If port 5000 is already in use, edit `app.py`:
```python
# Change this line:
app.run(debug=True, host='0.0.0.0', port=5000)
# To:
app.run(debug=True, host='0.0.0.0', port=8000)
```

### Permissions Error
On Linux/macOS, you may need to make the script executable:
```bash
chmod +x run.sh
```

### Module Not Found
Install dependencies manually:
```bash
pip install -r requirements.txt
```

## Network Access

To access from other computers on your network:

1. Find your computer's IP address
   - Windows: `ipconfig` (look for IPv4 Address)
   - Linux/macOS: `ifconfig` or `ip addr`

2. Access from other computers:
   ```
   http://YOUR_IP_ADDRESS:5000
   ```

## Performance Notes

- Processing time depends on number of participants and template complexity
- Typical generation: 1-5 seconds per 100 participants
- Server runs on your local machine - performance based on your computer specs

## File Cleanup

- Use "Clear All Files" button in the web interface
- Or manually delete files from `uploads/` and `results/` folders

## Getting Help

For more details, see `README.md`

## Next Steps

- Customize your PowerPoint template with your badge/certificate design
- Update Excel participant list with your data
- Run the server and start generating!
