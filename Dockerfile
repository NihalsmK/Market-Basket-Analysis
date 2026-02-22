# Market Basket Analysis - Docker Deployment
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY rule_generation.py .
COPY network_visualization.py .
COPY business_insights.py .
COPY report_generation.py .
COPY deploy_pipeline.py .

# Create directories
RUN mkdir -p /data /output

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Default command
ENTRYPOINT ["python", "deploy_pipeline.py"]
CMD ["--input", "/data/transactions.csv", "--output-dir", "/output"]
