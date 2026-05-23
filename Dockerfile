# NEXUS PRIME - Docker Support
FROM python:3.10-slim

LABEL maintainer="Nexus Prime Collective"
LABEL description="Local-First Autonomous AI Operating Layer"

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source
COPY . .

# Create nexus home
RUN mkdir -p /root/.nexus-prime

# Expose ports
# 7860 - Web UI
# 8765 - REST API
# 8766 - WebSocket
EXPOSE 7860 8765 8766

# Health check
HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
    CMD curl -f http://localhost:8765/api/health || exit 1

# Default: run CLI
CMD ["python", "-m", "nexus_prime.main", "--mode", "cli"]
