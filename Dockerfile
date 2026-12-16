FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Sistem bağımlılıkları ve curl
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Bağımlılıkları yükle
COPY requirements.txt /app/
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Entrypoint dosyasını doğrudan kopyala, CRLF temizle ve çalıştırma izni ver
COPY entrypoint.sh /app/entrypoint.sh
RUN tr -d '\r' < /app/entrypoint.sh > /app/entrypoint.tmp \
    && mv /app/entrypoint.tmp /app/entrypoint.sh \
    && chmod +x /app/entrypoint.sh

# Kalan proje dosyalarını kopyala
COPY . /app/

EXPOSE 8000

ENTRYPOINT ["/app/entrypoint.sh"]