FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y python3-tk \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY server/requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files from server directory
COPY server/app.py .
COPY server/templates/ templates/
COPY server/static/ static/
COPY server/config.json .

# Copy app modules from parent directory
COPY app/generator.py .
COPY app/get_excel_list.py .
COPY app/libs_gleb.py .
COPY app/libs_dima.py .

# Create directories for uploads and results
RUN mkdir -p uploads results

# Expose port
EXPOSE 5000

# Set environment variables
ENV FLASK_APP=app.py
ENV FLASK_ENV=production

# Run the application
CMD ["python", "app.py"]
