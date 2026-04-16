#!/bin/bash
# Setup script for Crop Advisory System - Linux/Mac

echo "============================================"
echo "Crop Advisory System - Setup Script"
echo "============================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    exit 1
fi

echo "[1/5] Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

echo "[2/5] Installing dependencies..."
pip install -r requirements.txt

echo "[3/5] Creating database and migrations..."
python manage.py makemigrations
python manage.py migrate

echo "[4/5] Loading initial crop data..."
python manage.py load_crops

echo ""
echo "============================================"
echo "[5/5] Setup Complete!"
echo "============================================"
echo ""
echo "Next steps:"
echo "1. Create superuser: python manage.py createsuperuser"
echo "2. Start server: python manage.py runserver"
echo "3. Access: http://localhost:8000"
echo ""
