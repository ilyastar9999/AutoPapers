from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import os
import json
import sys
import io
from pathlib import Path

# Add app directory to path for imports
server_dir = os.path.dirname(os.path.abspath(__file__))

# Try to find app modules in different locations
app_dir = "/app"

if not app_dir:
    raise RuntimeError(f"App directory with modules not found. Checked: {possible_paths}")

sys.path.insert(0, app_dir)

from generator import generate
from get_excel_list import fetch_dict_classes, fetch_list_classes
from libs_gleb import save_presentation, merge_all_classes
from libs_dima import load_config, create_folder

app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

# Configuration
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
RESULT_FOLDER = os.path.join(os.path.dirname(__file__), 'results')

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULT_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['RESULT_FOLDER'] = RESULT_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size


@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html')


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'service': 'AutoPapers Server'})


@app.route('/api/upload-excel', methods=['POST'])
def upload_excel():
    """Handle Excel file upload"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not file.filename.lower().endswith('.xls'):
            return jsonify({'error': 'File must be .xls format'}), 400
        
        filename = 'participants.xls'
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        return jsonify({'success': True, 'filename': filename, 'path': filepath})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/upload-template', methods=['POST'])
def upload_template():
    """Handle PowerPoint template upload"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not file.filename.lower().endswith('.pptx'):
            return jsonify({'error': 'File must be .pptx format'}), 400
        
        filename = 'template.pptx'
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        return jsonify({'success': True, 'filename': filename, 'path': filepath})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/sheets', methods=['GET'])
def get_sheets():
    """Get list of sheets from Excel file"""
    try:
        from get_excel_list import get_sheet_names
        
        excel_path = os.path.join(app.config['UPLOAD_FOLDER'], 'participants.xls')
        
        if not os.path.exists(excel_path):
            return jsonify({'error': 'Excel file not uploaded'}), 400
        
        sheets = get_sheet_names(excel_path)
        return jsonify({'sheets': sheets})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/classes', methods=['GET'])
def get_classes():
    """Get list of classes from Excel file"""
    try:
        excel_path = os.path.join(app.config['UPLOAD_FOLDER'], 'participants.xls')
        
        if not os.path.exists(excel_path):
            return jsonify({'error': 'Excel file not uploaded'}), 400
        
        sheet_index = int(request.args.get('sheet_index', 0))
        classes = fetch_list_classes(excel_path, sheet_index)
        return jsonify({'classes': classes})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/slides', methods=['GET'])
def get_slides():
    """Get number of slides in template"""
    try:
        from pptx import Presentation
        
        template_path = os.path.join(app.config['UPLOAD_FOLDER'], 'template.pptx')
        
        if not os.path.exists(template_path):
            return jsonify({'error': 'Template file not uploaded'}), 400
        
        presentation = Presentation(template_path)
        slide_count = len(presentation.slides)
        slides = list(range(1, slide_count + 1))
        
        return jsonify({'slides': slides, 'count': slide_count})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/generate', methods=['POST'])
def generate_badges():
    """Generate badges/certificates"""
    try:
        data = request.get_json()
        
        # Validate input
        if not data.get('slide_number'):
            return jsonify({'error': 'Slide number not provided'}), 400
        
        excel_path = os.path.join(app.config['UPLOAD_FOLDER'], 'participants.xls')
        template_path = os.path.join(app.config['UPLOAD_FOLDER'], 'template.pptx')
        
        if not os.path.exists(excel_path):
            return jsonify({'error': 'Excel file not found'}), 400
        if not os.path.exists(template_path):
            return jsonify({'error': 'Template file not found'}), 400
        
        # Get parameters
        sheet_index = int(data.get('sheet_index', 0))
        caps_mode = data.get('caps_mode', 'upper')
        
        # Get student data
        excel_dict = fetch_dict_classes(excel_path, sheet_index)
        
        if data.get('all_classes'):
            badge_class_list = merge_all_classes(excel_dict)
            output_filename = 'result_all.pptx'
        else:
            selected_class = data.get('class')
            if not selected_class or selected_class not in excel_dict:
                return jsonify({'error': 'Invalid class selected'}), 400
            badge_class_list = excel_dict[selected_class]
            output_filename = f'result_{selected_class}.pptx'
        
        # Generate presentation
        root_slide = int(data['slide_number']) - 1
        result = generate(template_path, badge_class_list, root_slide, caps_mode)
        
        # Save result
        result_path = os.path.join(app.config['RESULT_FOLDER'], output_filename)
        save_presentation(result, result_path)
        
        return jsonify({
            'success': True,
            'filename': output_filename,
            'message': f'Generated {len(badge_class_list)} badges successfully'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/download/<filename>', methods=['GET'])
def download_file(filename):
    """Download generated file"""
    try:
        result_path = os.path.join(app.config['RESULT_FOLDER'], filename)
        
        if not os.path.exists(result_path):
            return jsonify({'error': 'File not found'}), 404
        
        return send_file(result_path, as_attachment=True)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/results', methods=['GET'])
def list_results():
    """List all generated files"""
    try:
        files = []
        if os.path.exists(app.config['RESULT_FOLDER']):
            for filename in os.listdir(app.config['RESULT_FOLDER']):
                if filename.endswith('.pptx'):
                    filepath = os.path.join(app.config['RESULT_FOLDER'], filename)
                    size = os.path.getsize(filepath)
                    files.append({
                        'filename': filename,
                        'size': size,
                        'download_url': f'/api/download/{filename}'
                    })
        return jsonify({'files': files})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/cleanup', methods=['POST'])
def cleanup():
    """Clear uploaded files and results"""
    try:
        import shutil
        
        for folder in [app.config['UPLOAD_FOLDER'], app.config['RESULT_FOLDER']]:
            if os.path.exists(folder):
                shutil.rmtree(folder)
                os.makedirs(folder)
        
        return jsonify({'success': True, 'message': 'Cleanup completed'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def server_error(error):
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
