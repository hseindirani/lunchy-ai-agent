FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    HF_HOME=/app/.cache/huggingface

WORKDIR /app

# Install trusted CA certificates
RUN apt-get update && \
    apt-get install -y --no-install-recommends ca-certificates && \
    rm -rf /var/lib/apt/lists/*

# Create a non-root application user
RUN groupadd --system appgroup && \
    useradd --system --gid appgroup --create-home appuser

# Install Python dependencies
COPY requirements.txt .

RUN pip install --upgrade pip && \
    pip install torch==2.16.0 \
        --index-url https://download.pytorch.org/whl/cpu && \
    pip install -r requirements.txt

# Copy application source code
COPY --chown=appuser:appgroup . .

# Prepare the embedding model cache
RUN mkdir -p /app/.cache/huggingface && \
    chown -R appuser:appgroup /app

USER appuser

# Download the embedding model during image build
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2', device='cpu')"

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]