FROM python:3.11-slim

WORKDIR /app

# install system dependencies
#additional line
RUN apt-get update -o Acquire::ForceIPv4=true && \
    apt-get install -y \
    # apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    gcc \
    libglib2.0-0 \
    libgl1 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    && rm -rf /var/lib/apt/lists/*

# upgrade pip first
RUN pip install --upgrade pip

# copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

#(additional code)
# ✅ Pre-download the model here — after pip install, before copying source code (additional code)
RUN python -c "from sentence_transformers import SentenceTransformer; \
    SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')"

# copy project
COPY backend /app/backend
COPY agent_backend /app/agent_backend
COPY knowledge_store /app/knowledge_store

WORKDIR /app
# WORKDIR /app/backend

CMD ["python", "backend/ingestion_engine.py"]