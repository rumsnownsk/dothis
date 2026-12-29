FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

RUN apt-get update \
    && apt-get install -y gcc libpq-dev \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

COPY entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh
ENTRYPOINT ["bash", "/app/entrypoint.sh"]

# Пользователь в самом конце, плюс отдаём ему рабочие каталоги
RUN adduser --disabled-password --gecos "" appuser \
    && mkdir -p /app/staticfiles /app/static /app/logs /app/media \
    && chown -R appuser:appuser /app/staticfiles /app/static /app/logs /app/media

USER appuser

EXPOSE 8000

LABEL project=dothis

CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3", "--threads", "2", "--timeout", "120", "--max-requests", "500", "--max-requests-jitter", "50"]
