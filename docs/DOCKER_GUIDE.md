# 🐳 Docker Deployment Guide for DaisySites

Complete guide to running DaisySites in Docker containers.

---

## 📋 Prerequisites

- Docker Engine 20.10+
- Docker Compose 2.0+
- 2GB+ free disk space

**Install Docker:**
- **Mac**: [Docker Desktop for Mac](https://docs.docker.com/desktop/install/mac-install/)
- **Windows**: [Docker Desktop for Windows](https://docs.docker.com/desktop/install/windows-install/)
- **Linux**: `curl -fsSL https://get.docker.com | sh`

---

## 🚀 Quick Start (Development)

### 1. Setup Environment

```bash
# Copy environment template
cp .env.docker .env

# Edit .env with your settings (optional for development)
vim .env
```

### 2. Build and Start

```bash
# Build images and start all services
docker-compose up --build

# Or run in background (detached mode)
docker-compose up -d --build
```

### 3. Access Application

- **Website**: http://localhost:8000
- **Admin Panel**: http://localhost:8000/admin
  - Username: `admin`
  - Password: `admin123` (auto-created in dev mode)

### 4. View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f web
docker-compose logs -f db
docker-compose logs -f redis
```

### 5. Stop Services

```bash
# Stop containers (preserves data)
docker-compose stop

# Stop and remove containers (preserves volumes)
docker-compose down

# Stop and remove everything including volumes (⚠️ deletes data)
docker-compose down -v
```

---

## 🏗️ Architecture

### Default Setup (WhiteNoise Only - Recommended)
```
┌─────────────────────────────────────────────────┐
│                   Docker Host                    │
├─────────────────────────────────────────────────┤
│                                                  │
│  ┌──────────────────────────────────────┐      │
│  │   Django Web App (Port 8000)         │      │
│  │   + WhiteNoise (serves static files) │      │
│  └──────────────┬───────────────────────┘      │
│                 │                                │
│                 ↓                                │
│         ┌──────────────┐                        │
│         │  PostgreSQL  │                        │
│         │   Database   │                        │
│         │  (Port 5432) │                        │
│         └──────┬───────┘                        │
│                │                                 │
│                ↓                                 │
│         ┌──────────────┐                        │
│         │    Redis     │                        │
│         │    Cache     │                        │
│         │  (Port 6379) │                        │
│         └──────────────┘                        │
│                                                  │
└─────────────────────────────────────────────────┘
```

### With Nginx (Optional - High Traffic Only)
```
┌─────────────────────────────────────────────────┐
│                   Docker Host                    │
├─────────────────────────────────────────────────┤
│                                                  │
│  ┌──────────────┐  ┌──────────────┐            │
│  │   Nginx      │  │   Django     │            │
│  │  (Port 80)   │→ │   Web App    │            │
│  │  (Port 443)  │  │  (Port 8000) │            │
│  └──────────────┘  └──────┬───────┘            │
│         │                  │                     │
│         │                  ↓                     │
│         │          ┌──────────────┐             │
│         │          │  PostgreSQL  │             │
│         │          │   Database   │             │
│         │          │  (Port 5432) │             │
│         │          └──────────────┘             │
│         │                  │                     │
│         │                  ↓                     │
│         │          ┌──────────────┐             │
│         └─────────→│    Redis     │             │
│                    │    Cache     │             │
│                    │  (Port 6379) │             │
│                    └──────────────┘             │
│                                                  │
└─────────────────────────────────────────────────┘
```

**💡 Recommendation:** Start with WhiteNoise only. Add Nginx later if needed.

---

## 📦 Services

### 1. **web** - Django Application
- **Image**: Custom (built from Dockerfile)
- **Port**: 8000
- **Features**:
  - Gunicorn WSGI server
  - WhiteNoise for static files
  - Auto-reload on code changes (dev mode)
  - Health checks

### 2. **db** - PostgreSQL Database
- **Image**: postgres:15-alpine
- **Port**: 5432
- **Volume**: `postgres_data` (persistent)
- **Default Credentials**:
  - Database: `daisysites_db`
  - User: `postgres`
  - Password: `postgres`

### 3. **redis** - Cache Server
- **Image**: redis:7-alpine
- **Port**: 6379
- **Volume**: `redis_data` (persistent)
- **Features**:
  - AOF persistence
  - Health checks

### 4. **nginx** - Reverse Proxy (Optional - Usually NOT Needed!)
- **Image**: nginx:alpine
- **Ports**: 80 (HTTP), 443 (HTTPS)
- **Profile**: `production` (disabled by default)
- **Status**: ⚠️ **OPTIONAL** - WhiteNoise handles static files efficiently
- **When to use**: Only for high traffic (> 10k requests/day) or load balancing
- **Features**:
  - SSL/TLS termination
  - Static file serving (faster than WhiteNoise at scale)
  - Gzip compression
  - Security headers
  - Load balancing

**Note:** For most deployments, **WhiteNoise alone is sufficient**. Consider using a CDN (CloudFlare/CloudFront) instead of Nginx for better global performance.

---

## 🤔 WhiteNoise vs Nginx - Do I Need Both?

### Short Answer: **No! WhiteNoise is sufficient for most cases.**

### When to Use What:

#### ✅ WhiteNoise Only (Recommended)
**Use for:**
- Small to medium traffic (< 10,000 requests/day)
- Simple deployments (Heroku, Cloud Run, ECS)
- Single server setups
- Startups and MVPs

**Pros:**
- ✅ Simple configuration
- ✅ No extra container needed
- ✅ Works great for most sites
- ✅ Built-in compression and caching
- ✅ Automatic cache busting

**Cons:**
- ⚠️ Slightly slower than Nginx at very high scale
- ⚠️ No load balancing

#### ⚡ WhiteNoise + Nginx
**Use for:**
- High traffic (> 10,000 requests/day)
- Multiple app server instances
- Need load balancing
- Complex routing rules
- Rate limiting at edge

**Pros:**
- ✅ Faster static file serving
- ✅ Load balancing
- ✅ Better at handling slow clients
- ✅ Advanced caching rules

**Cons:**
- ❌ More complex setup
- ❌ Extra container to manage
- ❌ Usually overkill for small sites

### 💡 Best Practice: WhiteNoise + CDN

Instead of Nginx, use a CDN (CloudFlare/CloudFront):

```
User → CDN (global caching)
         ↓ (cache miss)
    WhiteNoise + Django
```

**Benefits:**
- ✅ Global edge caching
- ✅ DDoS protection
- ✅ Free SSL certificates
- ✅ No server configuration
- ✅ Better than Nginx for most cases

### 📊 Performance Comparison

| Setup | Requests/sec | Complexity | Cost |
|-------|-------------|------------|------|
| WhiteNoise | 500-800 | Low | $ |
| WhiteNoise + Nginx | 2000-3000 | Medium | $$ |
| WhiteNoise + CDN | 10000+ | Low | $ |

**Recommendation:** Start with WhiteNoise only. Add CDN when you have traffic. Add Nginx only if you need load balancing.

---

## 🛠️ Common Commands

### Container Management

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose stop

# Restart a service
docker-compose restart web

# View running containers
docker-compose ps

# Remove stopped containers
docker-compose rm
```

### Logs and Debugging

```bash
# View logs (all services)
docker-compose logs -f

# View logs (specific service)
docker-compose logs -f web

# Last 100 lines
docker-compose logs --tail=100 web

# Execute command in running container
docker-compose exec web python manage.py shell

# Access container shell
docker-compose exec web bash
```

### Database Operations

```bash
# Run migrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Django shell
docker-compose exec web python manage.py shell

# Database backup
docker-compose exec db pg_dump -U postgres daisysites_db > backup.sql

# Database restore
docker-compose exec -T db psql -U postgres daisysites_db < backup.sql
```

### Static Files

```bash
# Collect static files
docker-compose exec web python manage.py collectstatic --noinput

# Clear and rebuild
docker-compose exec web python manage.py collectstatic --noinput --clear
```

### Cache Management

```bash
# Check cache health
docker-compose exec web python manage.py check_cache

# Test cache operations
docker-compose exec web python manage.py check_cache --test

# Clear cache
docker-compose exec web python manage.py check_cache --clear
```

---

## 🔧 Configuration

### Environment Variables (.env)

```bash
# Django
DEBUG=True                          # Set to False in production
SECRET_KEY=your-secret-key          # Change in production!
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DB_NAME=daisysites_db
DB_USER=postgres
DB_PASSWORD=postgres                # Change in production!
DB_HOST=db
DB_PORT=5432

# Redis
CACHE_BACKEND=django_redis.cache.RedisCache
CACHE_LOCATION=redis://redis:6379/1

# Security
SECURE_SSL=False                    # Set to True in production
```

### Volume Mounts

**Development** (code changes reflected immediately):
```yaml
volumes:
  - .:/app                          # Mount source code
  - static_volume:/app/staticfiles
  - media_volume:/app/media
```

**Production** (code baked into image):
```yaml
volumes:
  - static_volume:/app/staticfiles
  - media_volume:/app/media
  # No source code mount
```

---

## 🚀 Production Deployment

### 1. Update Environment

```bash
# Edit .env for production
DEBUG=False
SECRET_KEY=generate-strong-random-key-here
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DB_PASSWORD=strong-database-password
SECURE_SSL=True
```

### 2. Build Production Image

```bash
# Build without cache
docker-compose build --no-cache

# Or use production compose file
docker-compose -f docker-compose.yml -f docker-compose.prod.yml build
```

### 3. Start with Production Settings

```bash
# Start with production config
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# Enable Nginx
docker-compose --profile production up -d
```

### 4. SSL Certificates

**Option A: Self-Signed (Development)**
```bash
# Generate certificate
./setup_local_ssl.sh

# Copy to nginx
cp ssl/* nginx/ssl/
```

**Option B: Let's Encrypt (Production)**
```bash
# Install certbot
docker-compose run --rm certbot certonly \
  --webroot \
  --webroot-path=/var/www/certbot \
  -d yourdomain.com \
  -d www.yourdomain.com

# Update nginx config to use Let's Encrypt certs
```

### 5. Health Checks

```bash
# Check all services
docker-compose ps

# Check web health
curl http://localhost:8000/

# Check database
docker-compose exec db pg_isready -U postgres

# Check redis
docker-compose exec redis redis-cli ping
```

---

## 🔍 Troubleshooting

### Issue: Container Won't Start

```bash
# Check logs
docker-compose logs web

# Check if port is already in use
lsof -i :8000

# Rebuild image
docker-compose build --no-cache web
docker-compose up -d
```

### Issue: Database Connection Failed

```bash
# Check if database is ready
docker-compose exec db pg_isready -U postgres

# Check database logs
docker-compose logs db

# Restart database
docker-compose restart db

# Wait for database to be ready
docker-compose exec web python manage.py migrate
```

### Issue: Static Files Not Loading

```bash
# Collect static files
docker-compose exec web python manage.py collectstatic --noinput --clear

# Check volume
docker volume ls
docker volume inspect daisysites_static_volume

# Restart web service
docker-compose restart web
```

### Issue: Redis Connection Failed

```bash
# Check Redis health
docker-compose exec redis redis-cli ping

# Check Redis logs
docker-compose logs redis

# Restart Redis
docker-compose restart redis
```

### Issue: Permission Denied

```bash
# Fix permissions (if mounting code)
docker-compose exec web chown -R appuser:appuser /app

# Or rebuild image
docker-compose build --no-cache web
```

---

## 🧪 Testing

### Run Tests in Container

```bash
# Run all tests
docker-compose exec web python manage.py test

# Run specific app tests
docker-compose exec web python manage.py test apps.products

# Run with coverage
docker-compose exec web coverage run --source='.' manage.py test
docker-compose exec web coverage report
```

---

## 📊 Monitoring

### Resource Usage

```bash
# Container stats
docker stats

# Specific container
docker stats daisysites_web

# Disk usage
docker system df

# Volume sizes
docker volume ls -q | xargs docker volume inspect | grep Mountpoint
```

### Performance Tuning

**Gunicorn Workers:**
```bash
# Formula: (2 x CPU cores) + 1
# For 2 cores: 5 workers
# Update in docker-compose.yml:
--workers 5
```

**Database Connections:**
```yaml
# In docker-compose.yml
db:
  command: postgres -c max_connections=200 -c shared_buffers=256MB
```

**Redis Memory:**
```yaml
redis:
  command: redis-server --maxmemory 256mb --maxmemory-policy allkeys-lru
```

---

## 🔄 Updates and Maintenance

### Update Application Code

```bash
# Pull latest code
git pull

# Rebuild and restart
docker-compose up -d --build

# Run migrations
docker-compose exec web python manage.py migrate

# Collect static files
docker-compose exec web python manage.py collectstatic --noinput
```

### Update Docker Images

```bash
# Pull latest base images
docker-compose pull

# Rebuild
docker-compose build --pull

# Restart
docker-compose up -d
```

### Cleanup

```bash
# Remove unused images
docker image prune -a

# Remove unused volumes
docker volume prune

# Remove everything unused
docker system prune -a --volumes
```

---

## 📦 Backup and Restore

### Backup

```bash
# Database backup
docker-compose exec db pg_dump -U postgres daisysites_db > backup_$(date +%Y%m%d).sql

# Media files backup
docker cp daisysites_web:/app/media ./media_backup

# Full backup script
./scripts/backup.sh
```

### Restore

```bash
# Database restore
docker-compose exec -T db psql -U postgres daisysites_db < backup_20260215.sql

# Media files restore
docker cp ./media_backup daisysites_web:/app/media
```

---

## 🎯 Best Practices

### Development

✅ Use volume mounts for live code reloading  
✅ Enable `DEBUG=True`  
✅ Use `--reload` flag for Gunicorn  
✅ Keep containers running with `docker-compose up`  
✅ Use `docker-compose logs -f` for debugging

### Production

✅ Set `DEBUG=False`  
✅ Use strong `SECRET_KEY`  
✅ Change default passwords  
✅ Enable HTTPS (`SECURE_SSL=True`)  
✅ Use production-grade database (managed PostgreSQL)  
✅ Set up automated backups  
✅ Monitor resource usage  
✅ Use health checks  
✅ Implement log aggregation  
✅ Use Docker secrets for sensitive data

---

## 🔐 Security Checklist

- [ ] Change `SECRET_KEY` in `.env`
- [ ] Change database password
- [ ] Set `DEBUG=False` in production
- [ ] Enable HTTPS (`SECURE_SSL=True`)
- [ ] Use valid SSL certificate (not self-signed)
- [ ] Set proper `ALLOWED_HOSTS`
- [ ] Enable firewall (only expose necessary ports)
- [ ] Regular security updates (`docker-compose pull`)
- [ ] Implement rate limiting
- [ ] Set up monitoring and alerts
- [ ] Regular backups
- [ ] Use Docker secrets for sensitive data

---

## 📚 Additional Resources

- **Docker Documentation**: https://docs.docker.com/
- **Docker Compose**: https://docs.docker.com/compose/
- **Django Deployment**: https://docs.djangoproject.com/en/stable/howto/deployment/
- **Gunicorn**: https://docs.gunicorn.org/
- **PostgreSQL**: https://www.postgresql.org/docs/
- **Redis**: https://redis.io/documentation

---

## 🆘 Getting Help

**Check logs first:**
```bash
docker-compose logs -f
```

**Common issues:**
1. Port already in use → Change port in `docker-compose.yml`
2. Database not ready → Wait a few seconds and retry
3. Permission denied → Check file ownership
4. Out of disk space → Run `docker system prune`

**Still stuck?** Check the logs and error messages carefully. Most issues are configuration-related.

---

## ✅ Summary

**Development:**
```bash
docker-compose up -d
# Access: http://localhost:8000
# Admin: admin/admin123
```

**Production:**
```bash
# Update .env (DEBUG=False, SECURE_SSL=True)
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

**Your DaisySites app is now containerized and production-ready!** 🚀
