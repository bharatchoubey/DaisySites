"""
Gunicorn configuration for DaisySites.

Usage:
  Development:  gunicorn config.wsgi:application -c gunicorn.conf.py
  Production:   gunicorn config.wsgi:application -c gunicorn.conf.py --env DJANGO_SETTINGS_MODULE=config.settings
"""

import multiprocessing
import os

# Server socket
bind = os.environ.get('GUNICORN_BIND', '0.0.0.0:8000')

# Worker processes
# Rule of thumb: (2 * CPU cores) + 1
workers = int(os.environ.get('GUNICORN_WORKERS', multiprocessing.cpu_count() * 2 + 1))

# Worker class
worker_class = 'sync'

# Threads per worker (for handling slow clients)
threads = int(os.environ.get('GUNICORN_THREADS', 2))

# Maximum requests per worker before restart (prevents memory leaks)
max_requests = 1000
max_requests_jitter = 50

# Timeout (seconds) - kill worker if it doesn't respond
timeout = 30

# Graceful timeout - time to finish serving requests during restart
graceful_timeout = 30

# Keep-alive connections timeout
keepalive = 5

# Logging
accesslog = os.environ.get('GUNICORN_ACCESS_LOG', '-')  # '-' means stdout
errorlog = os.environ.get('GUNICORN_ERROR_LOG', '-')     # '-' means stderr
loglevel = os.environ.get('GUNICORN_LOG_LEVEL', 'info')

# Process name (visible in ps/top)
proc_name = 'daisysites'

# Preload app for faster worker startup (shares memory)
preload_app = True

# Security: limit request sizes to prevent DoS
limit_request_line = 8190          # Max URL length
limit_request_fields = 100         # Max number of headers
limit_request_field_size = 8190    # Max header size
