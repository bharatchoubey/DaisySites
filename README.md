# DaisySites - Django E-Commerce Platform

A modern, scalable e-commerce platform built with Django, designed for selling products online with a clean and maintainable architecture.

## 🚀 Features

- **User Management**: Registration, login, profile management
- **Product Catalog**: Categories, products with multiple images, search and filtering
- **Shopping Cart**: Add/remove items, update quantities
- **Order Management**: Place orders, track order history, order status updates
- **Payment Integration**: Ready for payment gateway integration
- **Admin Panel**: Comprehensive Django admin for managing all aspects
- **REST API**: API endpoints for future mobile apps or integrations

## 📁 Project Structure

```
DaisySites/
├── config/                 # Project configuration
│   ├── settings.py        # Django settings
│   ├── urls.py            # Root URL configuration
│   ├── wsgi.py            # WSGI configuration
│   ├── middleware.py      # Custom middleware
│   └── asgi.py            # ASGI configuration
├── apps/                   # Application modules
│   ├── accounts/          # User authentication and profiles
│   ├── products/          # Product catalog and categories
│   ├── cart/              # Shopping cart functionality
│   ├── orders/            # Order processing
│   ├── payments/          # Payment handling
│   ├── blog/              # Blog functionality
│   ├── consultations/     # Consultation booking
│   └── api/               # REST API endpoints
├── templates/             # HTML templates
│   ├── base.html         # Base template
│   ├── products/         # Product templates
│   ├── cart/             # Cart templates
│   ├── orders/           # Order templates
│   ├── accounts/         # Account templates
│   └── errors/           # Custom error pages (404, 403, 500)
├── static/                # Static files
│   ├── css/              # Stylesheets
│   ├── js/               # JavaScript files
│   └── images/           # Static images
├── media/                 # User uploaded files
│   ├── products/         # Product images
│   └── categories/       # Category images
├── docs/                  # Documentation (14 comprehensive guides)
│   ├── README.md         # Documentation index
│   ├── DOCKER_GUIDE.md   # Complete Docker guide
│   ├── CACHE_*.md        # Cache management guides
│   └── ...               # Security, Git, and more
├── nginx/                 # Nginx configuration (optional)
│   ├── nginx.conf        # Main config
│   └── conf.d/           # Site-specific config
├── ssl/                   # SSL certificates (not committed)
│   └── README.md         # Certificate generation instructions
├── Dockerfile             # Docker image definition
├── docker-compose.yml     # Docker orchestration (dev)
├── docker-compose.prod.yml # Docker production config
├── docker-entrypoint.sh   # Container initialization
├── docker-start.sh        # Quick start script
├── cleanup.sh             # Project cleanup script
├── verify-before-push.sh  # Pre-commit verification
├── manage.py             # Django management script
├── requirements.txt      # Python dependencies
├── .env.docker           # Environment template
├── .dockerignore         # Docker exclusions
└── .gitignore           # Git ignore rules
```

## 🛠️ Installation

### Prerequisites

**Option A: Local Development**
- Python 3.8+
- PostgreSQL
- pip

**Option B: Docker (Recommended)**
- Docker Engine 20.10+
- Docker Compose 2.0+

### Setup Steps

#### 🐳 Option A: Docker Setup (Recommended - Fastest)

1. **Navigate to project**:
   ```bash
   cd /Users/bharat/Projects/personal-projects/DaisySites
   ```

2. **Setup environment**:
   ```bash
   cp .env.docker .env
   ```

3. **Build and start all services**:
   ```bash
   docker-compose up -d --build
   ```

4. **Access the application**:
   - **Website**: http://localhost:8000
   - **Admin Panel**: http://localhost:8000/admin
     - Username: `admin`
     - Password: `admin123`

5. **View logs**:
   ```bash
   docker-compose logs -f
   ```

6. **Stop services**:
   ```bash
   docker-compose down
   ```

**See [DOCKER_GUIDE.md](./DOCKER_GUIDE.md) for complete Docker documentation.**

---

#### 💻 Option B: Local Setup (Traditional)

1. **Navigate to project**:
   ```bash
   cd /Users/bharat/Projects/personal-projects/DaisySites
   ```

2. **Create and activate virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On macOS/Linux
   # or
   venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Create PostgreSQL database**:
   ```sql
   CREATE DATABASE daisysites_db;
   CREATE USER postgres WITH PASSWORD 'postgres';
   GRANT ALL PRIVILEGES ON DATABASE daisysites_db TO postgres;
   ```

6. **Run migrations**:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

7. **Create superuser**:
   ```bash
   python manage.py createsuperuser
   ```

8. **Collect static files**:
   ```bash
   python manage.py collectstatic --noinput
   ```

9. **Run development server**:
   
   **Option A: Django Development Server (Simple)**
   ```bash
   python manage.py runserver
   ```
   
   **Option B: Gunicorn with HTTP (Production-like)**
   ```bash
   gunicorn config.wsgi:application --bind=0.0.0.0:8000 --workers=1 --reload
   ```
   
   **Option C: Gunicorn with HTTPS (Recommended for Chrome)**
   ```bash
   # First, generate SSL certificate (one-time setup)
   ./setup_local_ssl.sh
   
   # Then start server with HTTPS
   gunicorn config.wsgi:application \
     --certfile=ssl/localhost-cert.pem \
     --keyfile=ssl/localhost-key.pem \
     --bind=0.0.0.0:8000 \
     --workers=1 \
     --reload
   ```

10. **Access the application**:
    - **HTTP**: http://localhost:8000 or http://127.0.0.1:8000
    - **HTTPS**: https://localhost:8000 (accept security warning on first visit)
    - **Admin Panel**: http://localhost:8000/admin or https://localhost:8000/admin

## 📦 Apps Overview

### Accounts
- Custom user model with extended profile fields
- User registration and authentication
- Profile management

### Products
- Product categories with images
- Products with multiple images
- Product reviews and ratings
- Search and filter functionality

### Cart
- Session-based and user-based cart
- Add, update, remove cart items
- Cart total calculations

### Orders
- Order creation from cart
- Order history and tracking
- Order status management (pending, processing, shipped, delivered, cancelled)

### Payments
- Payment processing workflow
- Multiple payment methods (card, PayPal, COD)
- Payment status tracking

### API
- REST API for all major functionality
- Ready for mobile app integration

## 🔧 Configuration

### Database
Update database settings in `.env`:
```
DB_NAME=daisysites_db
DB_USER=your_username
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

### Email
Configure email settings for order notifications:
```
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@example.com
EMAIL_HOST_PASSWORD=your-password
```

## 🎯 Running the Server

### Quick Start Commands

**Stop any running server:**
```bash
pkill -f gunicorn
```

**Start with HTTPS (Recommended - fixes Chrome HSTS issues):**
```bash
cd /Users/bharat/Projects/personal-projects/DaisySites && \
source venv/bin/activate && \
gunicorn config.wsgi:application \
  --certfile=ssl/localhost-cert.pem \
  --keyfile=ssl/localhost-key.pem \
  --bind=0.0.0.0:8000 \
  --workers=1 \
  --reload
```

**Start with HTTP:**
```bash
cd /Users/bharat/Projects/personal-projects/DaisySites && \
source venv/bin/activate && \
gunicorn config.wsgi:application \
  --bind=0.0.0.0:8000 \
  --workers=1 \
  --reload
```

### Gunicorn Options

| Option | Description |
|--------|-------------|
| `--bind=0.0.0.0:8000` | Listen on all interfaces, port 8000 |
| `--workers=1` | Single worker process (good for development) |
| `--reload` | Auto-restart on code changes |
| `--certfile` | SSL certificate for HTTPS |
| `--keyfile` | SSL private key for HTTPS |

### Troubleshooting

**Chrome shows "This site can't be reached":**
- Clear Chrome HSTS: Go to `chrome://net-internals/#hsts`
- Delete domain: `localhost`
- Use IP address: `http://127.0.0.1:8000`
- Or use HTTPS with the SSL certificate

**Cache issues (old content showing):**
```bash
# Hard refresh in browser
Ctrl+Shift+R  (Windows/Linux)
Cmd+Shift+R   (Mac)

# Or clear cache via management command
python manage.py check_cache --clear
```

**Static files not loading:**
```bash
python manage.py collectstatic --noinput --clear
pkill -f gunicorn
gunicorn config.wsgi:application --bind=0.0.0.0:8000 --workers=1 --reload
```

## 🚀 Deployment

For production deployment:

1. Set `DEBUG=False` in `.env`
2. Configure `ALLOWED_HOSTS`
3. Set a strong `SECRET_KEY`
4. Use a production database (PostgreSQL)
5. Configure static file serving (WhiteNoise included)
6. Set up proper media file storage (S3 recommended)
7. Use Gunicorn with multiple workers
8. Set up nginx as reverse proxy
9. Enable HTTPS with valid SSL certificate
10. Set `SECURE_SSL=True` in `.env`

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License

This project is open source and available under the MIT License.

## 👤 Author

Bharat

## 📚 Additional Documentation

All comprehensive guides are in the [`docs/`](./docs/) folder:

### Getting Started
- **[docs/DOCKER_GUIDE.md](./docs/DOCKER_GUIDE.md)** - Complete Docker deployment guide
- **[docs/GIT_COMMIT_GUIDE.md](./docs/GIT_COMMIT_GUIDE.md)** - Git safety and commit guide

### Cache Management
- **[docs/CACHE_STRATEGY.md](./docs/CACHE_STRATEGY.md)** - 48-hour caching strategy explained
- **[docs/CACHE_CORRUPTION_RECOVERY.md](./docs/CACHE_CORRUPTION_RECOVERY.md)** - Complete cache recovery guide
- **[docs/CACHE_QUICK_REFERENCE.md](./docs/CACHE_QUICK_REFERENCE.md)** - Quick commands and diagnostics

### Architecture & Deployment
- **[docs/WHITENOISE_VS_NGINX.md](./docs/WHITENOISE_VS_NGINX.md)** - WhiteNoise vs Nginx explained
- **[docs/DOCKER_SUMMARY.md](./docs/DOCKER_SUMMARY.md)** - Docker quick reference
- **[docs/ENTITY_RELATIONSHIP_DIAGRAM.md](./docs/ENTITY_RELATIONSHIP_DIAGRAM.md)** - Database ERD

### Security & Maintenance
- **[docs/SECURITY_AUDIT_REPORT.md](./docs/SECURITY_AUDIT_REPORT.md)** - Comprehensive security audit
- **[docs/CLEANUP_RECOMMENDATIONS.md](./docs/CLEANUP_RECOMMENDATIONS.md)** - Project cleanup guide
- **[docs/PRE_COMMIT_SUMMARY.md](./docs/PRE_COMMIT_SUMMARY.md)** - Pre-commit checklist

## 🛡️ Security Features

- ✅ CSRF Protection
- ✅ XSS Prevention
- ✅ SQL Injection Prevention (Django ORM)
- ✅ Rate Limiting (Login/Register)
- ✅ Session Fixation Prevention
- ✅ Content Security Policy (CSP)
- ✅ Secure Headers (HSTS, X-Frame-Options, etc.)
- ✅ Cache Corruption Protection
- ✅ File Upload Validation
- ✅ Atomic Transactions
- ✅ Password Validation

## 🔧 Cache Management

**Check cache health:**
```bash
python manage.py check_cache
```

**Test cache operations:**
```bash
python manage.py check_cache --test
```

**Clear corrupted cache:**
```bash
python manage.py check_cache --clear
```

## 🙏 Acknowledgments

- Django framework
- Django REST Framework
- PostgreSQL
- Materialize CSS
- WhiteNoise
- Gunicorn
