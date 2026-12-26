# Use Python 3.13
FROM python:3.13-slim

# Set the working directory
WORKDIR /service

# Configure Python
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Install required libraries
COPY docker/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY app/app.py ./app/app.py
COPY app/templates/index.html ./app/templates/index.html
COPY docker/server.py ./server.py

# Create data and model directories
RUN mkdir -p data/raw data/processed models

# Run as a non-root user
USER 10001:10001

# Application port
EXPOSE 8080

# Start the application
CMD ["python", "server.py"]