#!/bin/bash
# Generate self-signed SSL certificate for local development

echo "🔐 Generating self-signed SSL certificate for localhost..."

# Create ssl directory
mkdir -p ssl

# Generate certificate
openssl req -x509 -newkey rsa:4096 -nodes \
  -keyout ssl/localhost-key.pem \
  -out ssl/localhost-cert.pem \
  -days 365 \
  -subj "/CN=localhost" \
  -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"

echo "✅ SSL certificate generated!"
echo ""
echo "Now run Gunicorn with SSL:"
echo "gunicorn config.wsgi:application \\"
echo "  --certfile=ssl/localhost-cert.pem \\"
echo "  --keyfile=ssl/localhost-key.pem \\"
echo "  --bind=0.0.0.0:8000"
echo ""
echo "Then access via: https://localhost:8000"
echo "(Chrome will show a warning - click 'Advanced' → 'Proceed to localhost')"
