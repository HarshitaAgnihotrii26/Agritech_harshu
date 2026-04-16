from django.test import TestCase, Client
from django.urls import reverse
from .models import Crop, Location, FarmingPlan, WeatherData
from datetime import datetime, timedelta


class CropTestCase(TestCase):
    """Test cases for Crop model"""
    
    def setUp(self):
        self.crop = Crop.objects.create(
            name='rice',
            ideal_temp_min=20,
            ideal_temp_max=30,
            ideal_humidity_min=70,
            ideal_humidity_max=90,
            min_rainfall=1000,
            max_rainfall=2500,
            growing_period=150,
            nitrogen_requirement=80,
            phosphorus_requirement=40,
            potassium_requirement=40,
            description='Test Rice Crop'
        )

    def test_crop_creation(self):
        self.assertEqual(self.crop.name, 'rice')
        self.assertEqual(self.crop.growing_period, 150)

    def test_crop_string_representation(self):
        self.assertEqual(str(self.crop), 'Rice')


class LocationTestCase(TestCase):
    """Test cases for Location model"""
    
    def setUp(self):
        self.location = Location.objects.create(
            latitude=28.7041,
            longitude=77.1025,
            location_name='Delhi',
            district='South Delhi',
            state='Delhi'
        )

    def test_location_creation(self):
        self.assertEqual(self.location.location_name, 'Delhi')
        self.assertEqual(self.location.latitude, 28.7041)

    def test_location_string_representation(self):
        self.assertIn('Delhi', str(self.location))


class FarmingPlanTestCase(TestCase):
    """Test cases for FarmingPlan model"""
    
    def setUp(self):
        self.crop = Crop.objects.create(
            name='rice',
            ideal_temp_min=20,
            ideal_temp_max=30,
            ideal_humidity_min=70,
            ideal_humidity_max=90,
            min_rainfall=1000,
            max_rainfall=2500,
            growing_period=150,
            nitrogen_requirement=80,
            phosphorus_requirement=40,
            potassium_requirement=40,
        )
        self.location = Location.objects.create(
            latitude=28.7041,
            longitude=77.1025,
            location_name='Delhi',
            district='South Delhi',
            state='Delhi'
        )
        self.plan = FarmingPlan.objects.create(
            location=self.location,
            crop=self.crop,
            area_in_hectares=5.0,
            soil_type='Loamy',
            soil_fertility='high',
            planting_date=datetime.now().date(),
            expected_harvest_date=(datetime.now() + timedelta(days=150)).date(),
            irrigation_available=True,
            status='active'
        )

    def test_farming_plan_creation(self):
        self.assertEqual(self.plan.crop, self.crop)
        self.assertEqual(self.plan.area_in_hectares, 5.0)
        self.assertEqual(self.plan.status, 'active')

    def test_farming_plan_string_representation(self):
        self.assertIn('Rice', str(self.plan))


class WeatherDataTestCase(TestCase):
    """Test cases for WeatherData model"""
    
    def setUp(self):
        self.location = Location.objects.create(
            latitude=28.7041,
            longitude=77.1025,
            location_name='Delhi',
            district='South Delhi',
            state='Delhi'
        )
        self.weather = WeatherData.objects.create(
            location=self.location,
            temperature=25.5,
            humidity=65.0,
            rainfall=10.0,
            wind_speed=5.0,
            soil_ph=6.8
        )

    def test_weather_data_creation(self):
        self.assertEqual(self.weather.temperature, 25.5)
        self.assertEqual(self.weather.humidity, 65.0)


class ViewTestCase(TestCase):
    """Test cases for views"""
    
    def setUp(self):
        self.client = Client()

    def test_dashboard_view(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'advisor/dashboard.html')

    def test_location_list_view(self):
        response = self.client.get(reverse('location-list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'advisor/location_list.html')

    def test_crop_list_view(self):
        response = self.client.get(reverse('crop-list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'advisor/crop_list.html')
