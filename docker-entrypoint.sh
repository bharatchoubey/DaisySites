#!/bin/bash
set -e

echo "🚀 Starting DaisySites Docker entrypoint..."

# Wait for database to be ready
echo "⏳ Waiting for PostgreSQL..."
while ! nc -z $DB_HOST $DB_PORT; do
  sleep 0.1
done
echo "✅ PostgreSQL is ready!"

# Wait for Redis to be ready
echo "⏳ Waiting for Redis..."
while ! nc -z redis 6379; do
  sleep 0.1
done
echo "✅ Redis is ready!"

# Run migrations
echo "🔄 Running database migrations..."
python manage.py migrate --noinput

# Collect static files
echo "📦 Collecting static files..."
python manage.py collectstatic --noinput --clear

# Create superuser if it doesn't exist (for development)
if [ "$DEBUG" = "True" ]; then
    echo "👤 Creating superuser (development only)..."
    python manage.py shell << END
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print('✅ Superuser created: admin/admin123')
else:
    print('ℹ️  Superuser already exists')
END
fi

# Check cache health
echo "🔍 Checking cache health..."
python manage.py check_cache || echo "⚠️  Cache check failed (non-critical)"

echo "✅ Entrypoint complete! Starting application..."

# Execute the main command
exec "$@"
