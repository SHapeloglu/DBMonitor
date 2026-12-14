FROM python:3.12-slim
WORKDIR /app

# MSSQL ODBC Driver kurulumu
RUN apt-get update && apt-get install -y curl gnupg2 && \
    curl -sSL https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor -o /usr/share/keyrings/microsoft-prod.gpg && \
    echo "deb [arch=amd64 signed-by=/usr/share/keyrings/microsoft-prod.gpg] https://packages.microsoft.com/debian/12/prod bookworm main" > /etc/apt/sources.list.d/mssql-release.list && \
    apt-get update && \
    ACCEPT_EULA=Y apt-get install -y msodbcsql18 unixodbc-dev && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# Konteyner root olarak çalışmaz. Bağlanan ./config ve ./archive klasörlerinin içeriği uid 10001 tarafından okunabilir/yazılabilir olmalı.
RUN groupadd -r -g 10001 app && useradd -r -u 10001 -g app -d /app -s /usr/sbin/nologin app
COPY --chown=app:app . .
USER app
EXPOSE 8005
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8005"]
