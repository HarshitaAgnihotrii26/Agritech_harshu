# Developer Quick Reference Guide

## Quick Commands

### Setup & Installation
```bash
# Windows
setup.bat

# Linux/Mac
bash setup.sh
```

### Django Management
```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create admin user
python manage.py createsuperuser

# Load crop data
python manage.py load_crops

# Run tests
python manage.py test

# Run development server
python manage.py runserver

# Run on different port
python manage.py runserver 8080

# Shell access
python manage.py shell

# Database shell
python manage.py dbshell
```

### Virtual Environment
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

# Deactivate
deactivate
```

### Install Packages
```bash
# Install from requirements
pip install -r requirements.txt

# Add new package
pip install package_name
pip freeze > requirements.txt

# Uninstall package
pip uninstall package_name
```

---

## Project Structure Quick Reference

```
crop_advisory/
├── manage.py                    # Django management
├── requirements.txt             # Dependencies
├── README.md                    # Usage guide
├── SYSTEM_OVERVIEW.md          # Architecture
├── DEPLOYMENT_GUIDE.md         # Production guide
│
├── crop_advisory/              # Django project config
│   ├── settings.py            # Main settings
│   ├── urls.py                # Main URL routing
│   ├── wsgi.py                # WSGI application
│
├── advisor/                     # Main application
│   ├── models.py              # Database models (8 models)
│   ├── views.py               # Views (13+ views)
│   ├── forms.py               # Django forms
│   ├── admin.py               # Admin customization
│   ├── urls.py                # App URL routing
│   │
│   ├── ml_models/             # Machine Learning
│   │   ├── yield_predictor.py
│   │   ├── advisory_engine.py
│   │   ├── disease_detector.py
│   │
│   ├── templates/advisor/     # HTML templates (13+ templates)
│   │
│   ├── management/commands/   # Custom commands
│   │   └── load_crops.py
│   │
│   └── static/                # CSS, JS, Images
```

---

## Important Files & Their Purpose

| File | Purpose |
|------|---------|
| `models.py` | Database schema definition |
| `views.py` | URL handlers and business logic |
| `forms.py` | Form validation and rendering |
| `urls.py` | URL routing |
| `admin.py` | Admin interface customization |
| `ml_models/yield_predictor.py` | Yield prediction algorithm |
| `ml_models/advisory_engine.py` | Advisory generation logic |
| `ml_models/disease_detector.py` | Disease detection system |
| `templates/base.html` | Base template (all pages inherit) |
| `settings.py` | Django configuration |
| `requirements.txt` | Python dependencies |

---

## Database Models Summary

```python
Crop                # Crop varieties with requirements
Location            # Farm locations
WeatherData         # Environmental conditions
FarmingPlan         # Individual farming operations
YieldPrediction     # ML yield forecasts
CropAdvisory        # Recommendations
DiseaseDetection    # Disease/pest alerts
SystemLog           # Activity logs
```

---

## URL Routes

```
/                               # Dashboard
/locations/                     # Location list
/locations/add/                 # Add location
/locations/<id>/                # Location detail
/farms/                         # Farming plan list
/farms/add/                     # Create plan
/farms/<id>/                    # Plan detail
/crops/                         # Crop list
/crops/<id>/                    # Crop detail
/locations/<id>/weather/add/    # Add weather
/advisories/                    # Advisory list
/diseases/                      # Disease list
/reports/                       # Analytics
/admin/                         # Django admin
```

---

## Common Development Tasks

### Add a New Feature

1. **Update Model** (if needed)
   ```python
   # Add to advisor/models.py
   class NewModel(models.Model):
       field = models.CharField(max_length=100)
   ```

2. **Create Migration**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

3. **Add View** (if needed)
   ```python
   # Add to advisor/views.py
   class NewView(View):
       def get(self, request):
           return render(request, 'template.html')
   ```

4. **Add URL Route**
   ```python
   # Add to advisor/urls.py
   path('route/', NewView.as_view(), name='name'),
   ```

5. **Create Template** (if needed)
   ```html
   <!-- Create advisor/templates/advisor/template.html -->
   {% extends 'base.html' %}
   {% block content %}...{% endblock %}
   ```

### Add a New Crop

```python
# In load_crops.py add to crops_data list:
{
    'name': 'crop_name',
    'ideal_temp_min': 20,
    'ideal_temp_max': 30,
    ...
}

# Then run:
python manage.py load_crops
```

### Debug Tips

```python
# In views.py to debug:
from django.http import HttpResponse
import traceback

try:
    # Your code
except Exception as e:
    return HttpResponse(f"Error: {str(e)}<br><pre>{traceback.format_exc()}</pre>")

# Use Django shell
python manage.py shell
>>> from advisor.models import *
>>> Crop.objects.all()
>>> Location.objects.filter(district='Delhi')
```

---

## Testing

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test advisor

# Run specific test class
python manage.py test advisor.tests.CropTestCase

# Run with verbosity
python manage.py test -v 2

# Run with coverage
coverage run --source='.' manage.py test
coverage report
coverage html  # Generate HTML report
```

---

## Static Files

```bash
# Collect static files
python manage.py collectstatic

# Collect with clear
python manage.py collectstatic --clear

# Dry run
python manage.py collectstatic --dry-run

# No input
python manage.py collectstatic --noinput
```

---

## Admin Interface

Superuser access:
- URL: `http://localhost:8000/admin`
- Create admin: `python manage.py createsuperuser`

Admin features:
- Add/edit crops
- Manage locations
- View weather data
- Review advisories
- Monitor diseases

---

## Key Python Packages

```python
# Django
from django.db import models
from django.shortcuts import render, redirect
from django.views import View
from django.urls import reverse_lazy
from django.contrib import messages

# Data processing
import numpy as np
import pandas as pd
from sklearn import preprocessing

# Utilities
from datetime import datetime, timedelta
import requests
import json
```

---

## Settings Customization

Edit `crop_advisory/settings.py`:

```python
# Debug mode
DEBUG = True  # False in production

# Allowed hosts
ALLOWED_HOSTS = ['*']  # Specify in production

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Email
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# Time zone
TIME_ZONE = 'UTC'

# Language
LANGUAGE_CODE = 'en-us'
```

---

## Git Workflow

```bash
# Clone
git clone <repo>

# Create branch
git checkout -b feature/new-feature

# Make changes
git add .

# Commit
git commit -m "Add new feature"

# Push
git push origin feature/new-feature

# Create pull request
# (on GitHub/GitLab interface)

# Merge to main
git checkout main
git merge feature/new-feature
```

---

## Performance Optimization Tips

1. **Database Queries**
   ```python
   # Bad
   plans = FarmingPlan.objects.all()
   for plan in plans:
       print(plan.crop.name)  # N+1 query problem
   
   # Good
   plans = FarmingPlan.objects.select_related('crop')
   ```

2. **Caching**
   ```python
   from django.core.cache import cache
   
   cached = cache.get('key')
   if cached is None:
       cached = expensive_operation()
       cache.set('key', cached, 3600)  # 1 hour
   ```

3. **Pagination**
   ```python
   from django.core.paginator import Paginator
   
   paginator = Paginator(objects, 10)  # 10 per page
   page = paginator.get_page(1)
   ```

---

## Common Errors & Solutions

| Error | Solution |
|-------|----------|
| ModuleNotFoundError | `pip install -r requirements.txt` |
| django.db.migrations.exceptions.MigrationSchemaMissing | `python manage.py migrate` |
| Port already in use | `python manage.py runserver 8080` |
| Template not found | Check template path in settings |
| Database locked | Check if other process is using db |
| Static files not found | Run `collectstatic` command |

---

## Helpful Shortcuts

### Django ORM Quick Reference

```python
# Create
Crop.objects.create(name='rice', ideal_temp_min=20)

# Read
crop = Crop.objects.get(name='rice')
all_crops = Crop.objects.all()
filtered = Crop.objects.filter(growing_period__gte=100)

# Update
crop.ideal_temp_max = 30
crop.save()

# Delete
crop.delete()

# Query operations
count = Crop.objects.count()
exists = Crop.objects.filter(name='rice').exists()
first = Crop.objects.first()
last = Crop.objects.last()

# Ordering
ordered = Crop.objects.order_by('growing_period')
reverse = Crop.objects.order_by('-growing_period')

# Distinct
unique = Crop.objects.distinct()

# Aggregation
from django.db.models import Count, Avg
total = Crop.objects.count()
avg_period = Crop.objects.aggregate(Avg('growing_period'))
```

---

## Browser DevTools

1. **Network Tab**: Check API calls and static asset loading
2. **Console**: Check JavaScript errors
3. **Elements**: Inspect HTML and CSS
4. **Sources**: Debug JavaScript
5. **Performance**: Analyze page load performance

---

## Resources

- Django Documentation: https://docs.djangoproject.com
- Python Docs: https://docs.python.org
- Bootstrap Docs: https://getbootstrap.com/docs
- MDN Web Docs: https://developer.mozilla.org
- Real Python: https://realpython.com

---

## Version Info

```
Django: 4.2.0
Python: 3.8+
Database: SQLite (dev) / PostgreSQL (prod)
Frontend: Bootstrap 5
```

---

**Happy Coding! 🚀**
