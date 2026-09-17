FROM python:3.14-slim

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends stockfish \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu

COPY app/ ./app/
COPY humanchess/ ./humanchess/

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
