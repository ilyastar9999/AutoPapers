FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files from server directory
COPY app.py .
COPY templates/ templates/
COPY static/ static/
COPY config.json .

# Copy app modules from parent directory
COPY ../app/ /app/modules/

# Create directories for uploads and results
RUN mkdir -p uploads results

# Expose port
EXPOSE 5000

# Set environment variables
ENV FLASK_APP=app.py
ENV FLASK_ENV=production

# Run the application
CMD ["python", "app.py"]
