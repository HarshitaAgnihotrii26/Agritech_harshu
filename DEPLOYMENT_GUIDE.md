# Deployment Guide - Crop Advisory System

## Production Deployment Instructions

---

## 1. Pre-Deployment Checklist

### Security
- [ ] Change `SECRET_KEY` in settings.py
- [ ] Set `DEBUG = False`
- [ ] Configure `ALLOWED_HOSTS`
- [ ] Enable HTTPS/SSL certificates
- [ ] Set up strong database passwords
- [ ] Configure CORS if using API
- [ ] Enable CSRF protection
- [ ] Set secure cookie flags

### Infrastructure
- [ ] Database server ready (PostgreSQL recommended)
- [ ] Web server configured (Nginx/Apache)
- [ ] Application server ready (Gunicorn)
- [ ] Static files storage configured
- [ ] Media files storage configured
- [ ] Email service configured
- [ ] Domain name configured
- [ ] SSL certificate installed

### Performance
- [ ] Database indexed
- [ ] Caching configured (Redis)
- [ ] Static files minified
- [ ] Images optimized
- [ ] Load balancing setup (if needed)

---

## 2. Environment Setup

### Production Settings File

Create `crop_advisory/settings_production.py`:

```python
# Import from main settings
from .settings import *
import os
from pathlib import Path

# Security
DEBUG = False
ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']
SECRET_KEY = os.environ.get('SECRET_KEY', 'change-me-in-production')

# Database - PostgreSQL
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME', 'crop_advisory_prod'),
        'USER': os.environ.get('DB_USER', 'postgres'),
        'PASSWORD': os.environ.get('DB_PASSWORD'),
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '5432'),
    }
}

# SSL/HTTPS
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
CSRF_COOKIE_HTTPONLY = True
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Static Files
STATIC_URL = '/static/'
STATIC_ROOT = '/var/www/crop_advisory/staticfiles'
STATICFILES_STORAGE = 'django.contrib.staticfiles.storage.ManifestStaticFilesStorage'

# Media Files
MEDIA_URL = '/media/'
MEDIA_ROOT = '/var/www/crop_advisory/media'

# Email Configuration
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = os.environ.get('EMAIL_HOST', 'smtp.gmail.com')
EMAIL_PORT = int(os.environ.get('EMAIL_PORT', '587'))
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD')
DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL', 'noreply@cropadvisory.com')

# Logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': '/var/log/crop_advisory/django.log',
            'maxBytes': 1024 * 1024 * 15,  # 15MB
            'backupCount': 10,
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['file'],
        'level': 'INFO',
    },
}

# Allowed file uploads
DATA_UPLOAD_MAX_MEMORY_SIZE = 5242880  # 5MB
FILE_UPLOAD_MAX_MEMORY_SIZE = 5242880  # 5MB
```

### Environment Variables (.env)

Create `.env` file in project root:

```
DEBUG=False
SECRET_KEY=your-super-secret-key-here-change-me

# Database
DB_NAME=crop_advisory_prod
DB_USER=postgres
DB_PASSWORD=your-secure-password
DB_HOST=localhost
DB_PORT=5432

# Email
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@cropadvisory.com

# Domain
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# API Keys (for future weather APIs)
OPENWEATHERMAP_API_KEY=your-api-key-here
```

---

## 3. Database Migration (PostgreSQL)

### Install PostgreSQL

**Ubuntu/Debian**:
```bash
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib
```

**macOS**:
```bash
brew install postgresql
```

### Create Database User and Database

```bash
# Connect to PostgreSQL
sudo -u postgres psql

# Create database user
CREATE USER crop_user WITH PASSWORD 'strong_password_here';

# Create database
CREATE DATABASE crop_advisory_prod OWNER crop_user;

# Grant privileges
ALTER ROLE crop_user SET client_encoding TO 'utf8';
ALTER ROLE crop_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE crop_user SET default_transaction_deferrable TO on;
ALTER ROLE crop_user SET default_transaction_level TO 'read committed';
GRANT ALL PRIVILEGES ON DATABASE crop_advisory_prod TO crop_user;

# Exit psql
\q
```

### Update Django Settings

Install PostgreSQL adapter:
```bash
pip install psycopg2-binary
```

---

## 4. Application Server Setup (Gunicorn)

### Install Gunicorn

```bash
pip install gunicorn
```

### Create Gunicorn Configuration

`/etc/systemd/system/crop_advisory.service`:

```ini
[Unit]
Description=Crop Advisory System
After=network.target

[Service]
User=www-data
WorkingDirectory=/var/www/crop_advisory
ExecStart=/var/www/crop_advisory/venv/bin/gunicorn \
    --workers 3 \
    --worker-class sync \
    --bind unix:/run/gunicorn.sock \
    --timeout 60 \
    --access-logfile /var/log/crop_advisory/access.log \
    --error-logfile /var/log/crop_advisory/error.log \
    crop_advisory.wsgi:application

Restart=always

[Install]
WantedBy=multi-user.target
```

### Start Gunicorn Service

```bash
sudo systemctl daemon-reload
sudo systemctl start crop_advisory
sudo systemctl enable crop_advisory
sudo systemctl status crop_advisory
```

---

## 5. Web Server Setup (Nginx)

### Install Nginx

**Ubuntu/Debian**:
```bash
sudo apt-get install nginx
```

### Create Nginx Configuration

`/etc/nginx/sites-available/crop_advisory`:

```nginx
upstream crop_advisory {
    server unix:/run/gunicorn.sock fail_timeout=0;
}

server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    
    # Redirect HTTP to HTTPS
    location / {
        return 301 https://$server_name$request_uri;
    }
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;
    
    # SSL Certificates (Let's Encrypt)
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    
    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    
    # Logging
    access_log /var/log/nginx/crop_advisory_access.log;
    error_log /var/log/nginx/crop_advisory_error.log;
    
    # Static files
    location /static/ {
        alias /var/www/crop_advisory/staticfiles/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
    
    # Media files
    location /media/ {
        alias /var/www/crop_advisory/media/;
        expires 7d;
    }
    
    # Proxy to Gunicorn
    location / {
        proxy_pass http://crop_advisory;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
        proxy_buffering off;
        proxy_request_buffering off;
    }
}
```

### Enable Nginx Site

```bash
sudo ln -s /etc/nginx/sites-available/crop_advisory /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## 6. SSL Certificate Setup (Let's Encrypt)

### Install Certbot

```bash
sudo apt-get install certbot python3-certbot-nginx
```

### Generate Certificate

```bash
sudo certbot certonly --nginx -d yourdomain.com -d www.yourdomain.com
```

### Auto-Renewal

```bash
sudo certbot renew --dry-run
```

---

## 7. Database Migration & Setup

### Collect Static Files

```bash
cd /var/www/crop_advisory
source venv/bin/activate
python manage.py collectstatic --noinput --settings=crop_advisory.settings_production
```

### Run Migrations

```bash
python manage.py migrate --settings=crop_advisory.settings_production
```

### Load Initial Data

```bash
python manage.py load_crops --settings=crop_advisory.settings_production
```

### Create Superuser

```bash
python manage.py createsuperuser --settings=crop_advisory.settings_production
```

---

## 8. Backup Strategy

### Database Backups

Create `backup_db.sh`:

```bash
#!/bin/bash
BACKUP_DIR="/backups/crop_advisory"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/crop_advisory_$TIMESTAMP.sql.gz"

mkdir -p $BACKUP_DIR

pg_dump -U crop_user crop_advisory_prod | gzip > $BACKUP_FILE

# Keep only last 30 backups
find $BACKUP_DIR -name "*.sql.gz" -mtime +30 -delete

echo "Backup completed: $BACKUP_FILE"
```

Schedule with crontab:
```bash
# Edit crontab
crontab -e

# Add daily backup at 2 AM
0 2 * * * /scripts/backup_db.sh
```

---

## 9. Monitoring & Logging

### Log Files Location

```
/var/log/crop_advisory/django.log     # Django application logs
/var/log/crop_advisory/access.log     # Request access logs
/var/log/nginx/crop_advisory_*.log    # Nginx logs
```

### Monitor Logs

```bash
# Watch Django logs
tail -f /var/log/crop_advisory/django.log

# Watch Nginx access
tail -f /var/log/nginx/crop_advisory_access.log

# Monitor system
htop
```

### Set Up Alerts

Configure monitoring tools:
- New Relic
- Datadog
- Sentry (error tracking)
- UptimeRobot

---

## 10. Performance Optimization

### Enable Caching

Install Redis:
```bash
sudo apt-get install redis-server
```

Add to settings:
```python
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}
```

### Database Optimization

```sql
-- Create indexes
CREATE INDEX idx_farming_location ON advisor_farmingplan(location_id);
CREATE INDEX idx_farming_crop ON advisor_farmingplan(crop_id);
CREATE INDEX idx_weather_location ON advisor_weatherdata(location_id);
CREATE INDEX idx_weather_date ON advisor_weatherdata(recorded_at);

-- Analyze table
ANALYZE advisor_farmingplan;
ANALYZE advisor_weatherdata;
```

---

## 11. Testing Production Setup

### Pre-Launch Tests

```bash
# Test Django settings
python manage.py check --deploy --settings=crop_advisory.settings_production

# Test database connection
python manage.py dbshell

# Test static files
python manage.py collectstatic --dry-run

# Run tests
python manage.py test
```

### Load Testing

```bash
# Install locust
pip install locust

# Create locustfile.py with test scenarios
# Run load test
locust -f locustfile.py --host=https://yourdomain.com
```

---

## 12. Post-Deployment Checklist

- [ ] Verify application is running
- [ ] Check all pages load correctly
- [ ] Test admin panel access
- [ ] Verify SSL certificate validity
- [ ] Test responsiveness on mobile
- [ ] Check error logs for issues
- [ ] Monitor resource usage (CPU, Memory, Disk)
- [ ] Test backup/restore process
- [ ] Configure monitoring alerts
- [ ] Set up log rotation
- [ ] Document admin procedures
- [ ] Create runbook for common issues

---

## 13. Scaling Strategies

### Horizontal Scaling
- Multiple Gunicorn worker processes
- Load balancer (Nginx, HAProxy)
- Database read replicas
- Separate cache server

### Vertical Scaling
- Increase server resources (CPU, RAM)
- Optimize queries (indexes, caching)
- Implement CDN for static files
- Use message queue for async tasks (Celery)

---

## 14. Troubleshooting Production Issues

### Application won't start
```bash
sudo systemctl status crop_advisory
sudo journalctl -u crop_advisory -n 50
```

### Database connection issues
```bash
sudo -u postgres psql -l
psql -U crop_user -d crop_advisory_prod -c "SELECT 1"
```

### Static files not loading
```bash
sudo python manage.py collectstatic --noinput --clear
sudo chown www-data:www-data /var/www/crop_advisory/staticfiles -R
```

### Memory issues
```bash
free -h
ps aux --sort=-%mem | head
```

---

## 15. Security Hardening

### Additional Security Measures

```bash
# Fail2Ban
sudo apt-get install fail2ban

# UFW Firewall
sudo ufw enable
sudo ufw default deny incoming
sudo ufw allow 22/tcp  # SSH
sudo ufw allow 80/tcp  # HTTP
sudo ufw allow 443/tcp # HTTPS
sudo ufw status

# Disable root login
sudo sed -i 's/PermitRootLogin yes/PermitRootLogin no/' /etc/ssh/sshd_config
sudo systemctl restart ssh
```

---

## Support & Maintenance

For issues or updates:
- Document all custom configurations
- Maintain deployment runbook
- Regular security audits
- Periodic dependency updates
- Monitor performance metrics

---

**Deployment Status**: Ready for Production ✅
**Last Updated**: February 2026

Good luck with your deployment! 🚀
