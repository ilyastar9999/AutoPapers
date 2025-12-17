// API Base URL
const API_BASE = '/api';

// Cookie helper functions
const Cookie = {
    set(name, value, days = 365) {
        const expires = new Date(Date.now() + days * 864e5).toUTCString();
        document.cookie = `${name}=${encodeURIComponent(value)}; expires=${expires}; path=/`;
    },
    get(name) {
        const value = `; ${document.cookie}`;
        const parts = value.split(`; ${name}=`);
        if (parts.length === 2) return decodeURIComponent(parts.pop().split(';').shift());
        return null;
    },
    remove(name) {
        document.cookie = `${name}=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;`;
    }
};

// Configuration management
const Config = {
    save(key, value) {
        Cookie.set(`autopapers_${key}`, value);
    },
    get(key, defaultValue = null) {
        return Cookie.get(`autopapers_${key}`) || defaultValue;
    },
    saveAll(config) {
        Object.keys(config).forEach(key => this.save(key, config[key]));
    },
    clear() {
        ['sheet_index', 'class', 'all_classes', 'slide', 'caps_mode'].forEach(key => {
            Cookie.remove(`autopapers_${key}`);
        });
    }
};

// DOM Elements
const excelInput = document.getElementById('excelInput');
const pptxInput = document.getElementById('pptxInput');
const excelStatus = document.getElementById('excelStatus');
const pptxStatus = document.getElementById('pptxStatus');
const sheetSelect = document.getElementById('sheetSelect');
const classSelect = document.getElementById('classSelect');
const allClassesCheckbox = document.getElementById('allClassesCheckbox');
const slideSelect = document.getElementById('slideSelect');
const capsSelect = document.getElementById('capsSelect');
const generateBtn = document.getElementById('generateBtn');
const generateStatus = document.getElementById('generateStatus');
const resultsList = document.getElementById('resultsList');
const cleanupBtn = document.getElementById('cleanupBtn');

// State
const state = {
    excelUploaded: false,
    pptxUploaded: false,
    sheets: [],
    classes: [],
    slides: [],
};

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    loadConfig();
    loadResults();
});

// Event Listeners
excelInput.addEventListener('change', handleExcelUpload);
pptxInput.addEventListener('change', handlePptxUpload);
allClassesCheckbox.addEventListener('change', handleAllClassesToggle);
generateBtn.addEventListener('click', handleGenerate);
cleanupBtn.addEventListener('click', handleCleanup);

// Save config on change
sheetSelect.addEventListener('change', () => {
    Config.save('sheet_index', sheetSelect.value);
    loadClasses();
});
classSelect.addEventListener('change', () => {
    Config.save('class', classSelect.value);
    updateGenerateButtonState();
});
slideSelect.addEventListener('change', () => {
    Config.save('slide', slideSelect.value);
    updateGenerateButtonState();
});
capsSelect.addEventListener('change', () => {
    Config.save('caps_mode', capsSelect.value);
});

// Load saved configuration
function loadConfig() {
    // Restore caps mode
    const savedCapsMode = Config.get('caps_mode', 'upper');
    capsSelect.value = savedCapsMode;

    // Restore all classes checkbox
    const savedAllClasses = Config.get('all_classes', 'false');
    allClassesCheckbox.checked = savedAllClasses === 'true';
    if (allClassesCheckbox.checked) {
        classSelect.disabled = true;
    }
}

// Excel Upload Handler
async function handleExcelUpload(event) {
    const file = event.target.files[0];
    if (!file) return;

    excelStatus.textContent = 'Uploading...';
    excelStatus.className = 'status loading';

    try {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch(`${API_BASE}/upload-excel`, {
            method: 'POST',
            body: formData,
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Upload failed');
        }

        const result = await response.json();
        state.excelUploaded = true;
        excelStatus.textContent = `✓ ${result.filename} uploaded`;
        excelStatus.className = 'status success';

        // Load sheets first
        await loadSheets();
        // Then load classes
        await loadClasses();
        updateGenerateButtonState();
    } catch (error) {
        excelStatus.textContent = `✗ ${error.message}`;
        excelStatus.className = 'status error';
        state.excelUploaded = false;
    }
}

// PPTX Upload Handler
async function handlePptxUpload(event) {
    const file = event.target.files[0];
    if (!file) return;

    pptxStatus.textContent = 'Uploading...';
    pptxStatus.className = 'status loading';

    try {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch(`${API_BASE}/upload-template`, {
            method: 'POST',
            body: formData,
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Upload failed');
        }

        const result = await response.json();
        state.pptxUploaded = true;
        pptxStatus.textContent = `✓ ${result.filename} uploaded`;
        pptxStatus.className = 'status success';

        // Load slides
        await loadSlides();
        updateGenerateButtonState();
    } catch (error) {
        pptxStatus.textContent = `✗ ${error.message}`;
        pptxStatus.className = 'status error';
        state.pptxUploaded = false;
    }
}

// Load Sheets
async function loadSheets() {
    try {
        const response = await fetch(`${API_BASE}/sheets`);
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Failed to load sheets');
        }

        const result = await response.json();
        state.sheets = result.sheets;

        // Populate sheet select
        sheetSelect.innerHTML = '';
        result.sheets.forEach((sheet, index) => {
            const option = document.createElement('option');
            option.value = index;
            option.textContent = `${index + 1}. ${sheet}`;
            sheetSelect.appendChild(option);
        });

        sheetSelect.disabled = false;

        // Restore saved sheet index
        const savedSheetIndex = Config.get('sheet_index', '0');
        if (savedSheetIndex && sheetSelect.querySelector(`option[value="${savedSheetIndex}"]`)) {
            sheetSelect.value = savedSheetIndex;
        }
    } catch (error) {
        console.error('Error loading sheets:', error);
    }
}

// Load Classes
async function loadClasses() {
    try {
        const sheetIndex = sheetSelect.value || 0;
        const response = await fetch(`${API_BASE}/classes?sheet_index=${sheetIndex}`);
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Failed to load classes');
        }

        const result = await response.json();
        state.classes = result.classes;

        // Populate class select
        classSelect.innerHTML = '<option value="">-- Выберите класс --</option>';
        result.classes.forEach((cls) => {
            const option = document.createElement('option');
            option.value = cls;
            option.textContent = cls;
            classSelect.appendChild(option);
        });

        classSelect.disabled = false;

        // Restore saved class
        const savedClass = Config.get('class');
        if (savedClass && classSelect.querySelector(`option[value="${savedClass}"]`)) {
            classSelect.value = savedClass;
        }

        updateGenerateButtonState();
    } catch (error) {
        console.error('Error loading classes:', error);
    }
}

// Load Slides
async function loadSlides() {
    try {
        const response = await fetch(`${API_BASE}/slides`);
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Failed to load slides');
        }

        const result = await response.json();
        state.slides = result.slides;

        // Populate slide select
        slideSelect.innerHTML = '<option value="">-- Выберите слайд --</option>';
        result.slides.forEach((slide) => {
            const option = document.createElement('option');
            option.value = slide;
            option.textContent = `Слайд ${slide}`;
            slideSelect.appendChild(option);
        });

        slideSelect.disabled = false;

        // Restore saved slide
        const savedSlide = Config.get('slide');
        if (savedSlide && slideSelect.querySelector(`option[value="${savedSlide}"]`)) {
            slideSelect.value = savedSlide;
        }

        updateGenerateButtonState();
    } catch (error) {
        console.error('Error loading slides:', error);
    }
}

// Handle All Classes Toggle
function handleAllClassesToggle(event) {
    if (event.target.checked) {
        classSelect.disabled = true;
        classSelect.value = '';
    } else {
        classSelect.disabled = false;
    }
    Config.save('all_classes', event.target.checked);
    updateGenerateButtonState();
}

// Update Generate Button State
function updateGenerateButtonState() {
    const isReady =
        state.excelUploaded &&
        state.pptxUploaded &&
        slideSelect.value !== '' &&
        (allClassesCheckbox.checked || classSelect.value !== '');

    generateBtn.disabled = !isReady;
}

// Handle Generate
async function handleGenerate() {
    generateBtn.disabled = true;
    generateStatus.textContent = 'Генерация...';
    generateStatus.className = 'status loading';

    try {
        const payload = {
            slide_number: parseInt(slideSelect.value),
            all_classes: allClassesCheckbox.checked,
            class: classSelect.value,
            sheet_index: parseInt(sheetSelect.value || 0),
            caps_mode: capsSelect.value,
        };

        const response = await fetch(`${API_BASE}/generate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(payload),
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Generation failed');
        }

        const result = await response.json();
        generateStatus.textContent = `✓ ${result.message}`;
        generateStatus.className = 'status success';

        // Load results
        await loadResults();
    } catch (error) {
        generateStatus.textContent = `✗ ${error.message}`;
        generateStatus.className = 'status error';
    } finally {
        generateBtn.disabled = false;
    }
}

// Load Results
async function loadResults() {
    try {
        const response = await fetch(`${API_BASE}/results`);
        if (!response.ok) {
            throw new Error('Failed to load results');
        }

        const result = await response.json();

        if (result.files.length === 0) {
            resultsList.innerHTML =
                '<div class="result-empty">Нет сгенерированных файлов</div>';
            return;
        }

        resultsList.innerHTML = result.files
            .map(
                (file) => `
            <div class="result-item">
                <div class="result-info">
                    <div class="result-name">${escapeHtml(file.filename)}</div>
                    <div class="result-size">${formatFileSize(file.size)}</div>
                </div>
                <a href="${file.download_url}" class="btn btn-download">Скачать</a>
            </div>
        `
            )
            .join('');
    } catch (error) {
        console.error('Error loading results:', error);
        resultsList.innerHTML =
            '<div class="result-empty">Ошибка загрузки результатов</div>';
    }
}

// Handle Cleanup
async function handleCleanup() {
    if (!confirm('Это удалит все загруженные файлы и результаты. Продолжить?')) {
        return;
    }

    cleanupBtn.disabled = true;

    try {
        const response = await fetch(`${API_BASE}/cleanup`, {
            method: 'POST',
        });

        if (!response.ok) {
            throw new Error('Cleanup failed');
        }

        // Reset state
        state.excelUploaded = false;
        state.pptxUploaded = false;
        state.classes = [];
        state.slides = [];

        // Reset UI
        excelInput.value = '';
        pptxInput.value = '';
        excelStatus.textContent = '';
        pptxStatus.textContent = '';
        sheetSelect.innerHTML = '<option value="0">-- Лист 1 (по умолчанию) --</option>';
        sheetSelect.disabled = true;
        classSelect.innerHTML = '<option value="">-- Выберите класс --</option>';
        classSelect.disabled = true;
        slideSelect.innerHTML = '<option value="">-- Выберите слайд --</option>';
        slideSelect.disabled = true;
        allClassesCheckbox.checked = false;
        generateStatus.textContent = '';
        resultsList.innerHTML = '';

        // Clear saved config
        Config.clear();

        updateGenerateButtonState();
    } catch (error) {
        alert('Ошибка очистки: ' + error.message);
    } finally {
        cleanupBtn.disabled = false;
    }
}

// Utility Functions
function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;',
    };
    return text.replace(/[&<>"']/g, (m) => map[m]);
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
}
