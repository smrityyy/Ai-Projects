FROM python:3.13-slim

WORKDIR /app

# CPU-only PyTorch keeps the image much smaller (the server has no GPU)
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download the embedding model at build time so the first request is fast
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"

COPY src ./src

EXPOSE 8501

CMD ["streamlit", "run", "src/agentic_ai/app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
