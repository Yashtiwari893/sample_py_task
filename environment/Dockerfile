# ---------------------------------------------------------------------------
# Job Queue API — Benchmark Environment
# ---------------------------------------------------------------------------
FROM python:3.12-slim

LABEL maintainer="benchmark"
LABEL description="Flask Job Queue API debugging task"

# Set working directory
WORKDIR /app

# Install dependencies first (layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source (the buggy version)
COPY app.py .

# Copy test suite (read-only for agent)
COPY tests/ tests/

# Expose the Flask port (useful for manual inspection)
EXPOSE 5000

# Default command: run the test suite
CMD ["pytest", "tests/", "-v", "--tb=short"]
