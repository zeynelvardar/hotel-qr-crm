#!/bin/sh
set -e

echo "==> Running database migrations..."
python manage.py migrate --noinput

echo "==> Collecting static files..."
python manage.py collectstatic --noinput

if [ "$#" -gt 0 ]; then
  exec "$@"
fi

echo "==> Starting Daphne ASGI Server..."
exec daphne -b 0.0.0.0 -p 8000 config.asgi:application