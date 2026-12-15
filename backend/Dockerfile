FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_ENV=production

WORKDIR /app

COPY requirements/ requirements/
RUN pip install --no-cache-dir -r requirements/production.txt

COPY . .
RUN chmod +x docker/entrypoint.sh

ENV SECRET_KEY=temporary-build-secret-key-not-for-production
RUN python manage.py collectstatic --noinput

EXPOSE 8080

CMD ["docker/entrypoint.sh"]
