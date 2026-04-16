# AI-Based Crop Advisory and Yield Prediction System

## Overview

This is a comprehensive web-based **AI-powered crop advisory and yield prediction system** built with Django. It provides intelligent recommendations for farmers based on:

- **Weather Conditions**: Temperature, humidity, rainfall, wind speed, soil data
- **Crop Requirements**: Optimal conditions for each crop type
- **Soil Analysis**: Soil type, fertility status, and pH levels
- **Disease Detection**: Early warning system for pests and diseases
- **Yield Prediction**: ML-based forecasting using environmental factors

## How It Works

Your app analyzes:
- **Soil nutrients** (NPK levels, pH)
- **Weather conditions**
- **Temperature & rainfall patterns**
- **Historical yield data**

📌 Then it suggests:
- The most suitable crop for that land
- Season-wise recommendations
- Risk level of crop failure

👉 This helps farmers choose the most profitable and suitable crop. The system gives:
- When to irrigate
- How much water to use
- Type & quantity of fertilizer
- Seasonal crop care guidance

👉 Reduces water wastage and input cost.

## Advanced Features

### Weather Alert System
The app can:
- **Send rainfall alerts** for optimal irrigation timing
- **Extreme heat warnings** to protect crops from heat stress
- **Storm/cyclone notifications** for disaster preparedness
- **Seasonal forecast updates** for long-term planning

👉 Helps farmers take preventive actions and minimize crop losses.

### Data-Driven Decision Dashboard
The app provides:
- **Visual graphs & charts** for weather patterns and crop performance
- **Historical performance tracking** of yields and profits
- **Profitability analysis** comparing different crops and methods
- **Comparative crop performance** across seasons and locations

👉 Makes farming data-driven instead of guesswork-based.

## Features

### 1. **Crop Advisory System**
- Real-time recommendations based on weather and soil conditions
- Irrigation scheduling recommendations
- Fertilizer application guidance
- Disease and pest management advisories
- Harvest preparation alerts

### 2. **Yield Prediction**
- ML-based yield forecasting for different crops
- Confidence scoring for predictions
- Factor-wise analysis (weather, soil, management, historical)
- Crop-specific yield optimization

### 3. **Disease & Pest Detection**
- Early warning for common crop diseases
- Severity assessment based on environmental conditions
- Treatment recommendations
- Integrated Pest Management (IPM) strategies

### 4. **Weather Integration**
- Manual weather data entry
- Weather condition tracking
- Historical weather analysis
- Condition-based advisories

### 5. **Location Management**
- Track multiple farm locations
- GPS coordinates storage
- Location-specific recommendations

### 6. **Reporting & Analytics**
- Farm performance reports
- Crop-wise statistics
- Advisory effectiveness tracking
- Yield predictions summary

## Supported Crops

- Rice
- Wheat
- Corn/Maize
- Cotton
- Sugarcane
- Soybean
- Potato
- Tomato
- Onion
- Groundnut
- Chilli
- and more...

## Tech Stack

- **Backend**: Django 4.2
- **Database**: SQLite (development) / PostgreSQL (production)
- **Frontend**: Bootstrap 5, HTML5, CSS3, JavaScript
- **ML**: NumPy, Scikit-learn, Pandas
- **APIs**: RESTful endpoints

## Installation & Setup

### Prerequisites
- Python 3.8+
- pip (Python package manager)
- Virtual environment (recommended)

### Step 1: Clone/Extract the Project
```bash
cd crop_advisory
```

### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Database Setup
```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser (admin account)
python manage.py createsuperuser

# Load initial crop data
python manage.py load_crops

# Load location data
python manage.py load_locations

# Load showcase farming plans (optional)
python manage.py load_farming_plans
```
```

### Step 5: Run Development Server
```bash
python manage.py runserver
```

The application will be available at: `http://localhost:8000`

Admin panel: `http://localhost:8000/admin`

## Usage

### 1. **Add a Location**
- Go to "Locations" → "Add Location"
- Enter coordinates (latitude, longitude)
- Provide location name, district, and state

### 2. **Create Farming Plan**
- Go to "Farming Plans" → "New Plan"
- Select location and crop type
- Enter farm details (area, soil type, irrigation)
- Set planting and harvest dates
- **Note**: Showcase examples are pre-loaded for demonstration

### 3. **Record Weather Data**
- Go to a location's detail page
- Click "Record Weather"
- Enter current weather conditions
- System will auto-generate advisories

### 4. **View Advisories**
- Check "Advisories" section for crop recommendations
- Advisories are prioritized (Urgent, High, Medium, Low)
- Follow treatment recommendations for diseases

### 5. **Check Yield Prediction**
- Open farming plan details
- View predicted yield with confidence score
- Understand contributing factors

## Key ML Models

### Yield Prediction Model
```
predicted_yield = (
    weather_score × 0.30 +
    soil_score × 0.25 +
    management_score × 0.25 +
    historical_score × 0.20
) × base_yield × crop_multiplier
```

### Disease Risk Calculation
- Temperature favorability (0-1.5)
- Humidity favorability (0-1.2)
- Growth stage multiplier (0-1.2)
- Historical prevalence factor

### Advisory Generation
- Rule-based system with crop-specific thresholds
- Time-based recommendations (growth stages)
- Weather-triggered alerts
- Nutrient stage-specific fertilizer guidance

## Database Models

- **Crop**: Crop types with optimal conditions
- **Location**: Farm locations with coordinates
- **WeatherData**: Environmental data recordings
- **FarmingPlan**: Individual farming operations
- **YieldPrediction**: ML predictions with confidence
- **CropAdvisory**: Generated recommendations
- **DiseaseDetection**: Detected pests/diseases
- **SystemLog**: Activity logging

## API Endpoints (Future)

```
GET    /api/crops/                 # List all crops
GET    /api/locations/             # List locations
POST   /api/farming-plans/         # Create farming plan
GET    /api/predictions/{id}/      # Get yield prediction
GET    /api/advisories/            # List advisories
GET    /api/diseases/              # List diseases
```

## Configuration

Edit `crop_advisory/settings.py` for:
- Database settings (PostgreSQL, MySQL, etc.)
- Email configuration
- Weather API keys
- Static files location
- Allowed hosts

## Production Deployment

1. Change `DEBUG = False` in settings
2. Update `SECRET_KEY` with strong key
3. Configure allowed hosts
4. Use PostgreSQL instead of SQLite
5. Set up Gunicorn/Nginx
6. Enable HTTPS/SSL
7. Configure static files serving
8. Set up regular backups

## Troubleshooting

### Port Already in Use
```bash
python manage.py runserver 8080
```

### Database Issues
```bash
python manage.py flush --no-input  # Reset database
python manage.py migrate
python manage.py load_crops
```

### Missing Static Files
```bash
python manage.py collectstatic
```

## Future Enhancements

- [ ] Mobile app (iOS/Android)
- [ ] Real-time weather API integration
- [ ] Satellite imagery analysis for field monitoring
- [ ] Market price prediction
- [ ] Voice-based advisory (local languages)
- [ ] IoT sensor integration
- [ ] Advanced ML models (Deep Learning)
- [ ] Multi-language support
- [ ] Farmer community forum

## Support & Contribution

For bugs and feature requests, please open an issue or contact the development team.

## License

This project is developed for agricultural purposes and is open for modifications and improvements.

---

**Built for Better Farming** 🌾

Last Updated: February 2026
