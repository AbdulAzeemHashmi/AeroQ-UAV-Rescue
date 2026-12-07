FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt /app/requirements.txt

# Install CPU-only PyTorch first to keep image size compact
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu && \
    pip install --no-cache-dir -r /app/requirements.txt

COPY backend /app/backend
COPY models /app/models
COPY data /app/data

WORKDIR /app/backend

EXPOSE 8000

CMD ["uvicorn", "aeroq.main:app", "--host", "0.0.0.0", "--port", "8000"]
