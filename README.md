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
│   └── asgi.py            # ASGI configuration
├── apps/                   # Application modules
│   ├── accounts/          # User authentication and profiles
│   ├── products/          # Product catalog and categories
│   ├── cart/              # Shopping cart functionality
│   ├── orders/            # Order processing
│   ├── payments/          # Payment handling
│   └── api/               # REST API endpoints
├── templates/             # HTML templates
│   ├── base.html         # Base template
│   ├── products/         # Product templates
│   ├── cart/             # Cart templates
│   ├── orders/           # Order templates
│   └── accounts/         # Account templates
├── static/                # Static files
│   ├── css/              # Stylesheets
│   ├── js/               # JavaScript files
│   └── images/           # Static images
├── media/                 # User uploaded files
│   ├── products/         # Product images
│   └── categories/       # Category images
├── manage.py             # Django management script
├── requirements.txt      # Python dependencies
├── .env.example         # Environment variables template
└── .gitignore           # Git ignore rules
```

## 🛠️ Installation

### Prerequisites

- Python 3.8+
- PostgreSQL
- pip

### Setup Steps

1. **Clone the repository** (or navigate to the project):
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

8. **Run development server**:
   ```bash
   python manage.py runserver
   ```

9. **Access the application**:
   - Website: http://localhost:8000
   - Admin Panel: http://localhost:8000/admin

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

## 🚀 Deployment

For production deployment:

1. Set `DEBUG=False` in `.env`
2. Configure `ALLOWED_HOSTS`
3. Set a strong `SECRET_KEY`
4. Use a production database
5. Configure static file serving
6. Set up proper media file storage
7. Use a production server (gunicorn/uwsgi)
8. Set up nginx as reverse proxy
9. Enable HTTPS

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License

This project is open source and available under the MIT License.

## 👤 Author

Bharat

## 🙏 Acknowledgments

- Django framework
- Django REST Framework
- PostgreSQL
