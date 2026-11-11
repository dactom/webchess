FROM python:3.14-slim

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends stockfish libqt5widgets5t64 libsdl2-2.0-0 libsdl2-ttf-2.0-0 libgl1 libasound2t64 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu

COPY app/ ./app/
COPY humanchess/ ./humanchess/

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
