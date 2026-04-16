from django.db import models
from django.utils import timezone

class Crop(models.Model):
    """Model for crop information"""
    CROP_TYPES = [
        ('rice', 'Rice'),
        ('wheat', 'Wheat'),
        ('corn', 'Corn/Maize'),
        ('cotton', 'Cotton'),
        ('sugarcane', 'Sugarcane'),
        ('soybean', 'Soybean'),
        ('potato', 'Potato'),
        ('tomato', 'Tomato'),
        ('onion', 'Onion'),
        ('groundnut', 'Groundnut'),
        ('chilli', 'Chilli'),
        ('other', 'Other'),
    ]
    
    name = models.CharField(max_length=100, choices=CROP_TYPES, unique=True)
    ideal_temp_min = models.FloatField(help_text="Minimum ideal temperature in Celsius")
    ideal_temp_max = models.FloatField(help_text="Maximum ideal temperature in Celsius")
    ideal_humidity_min = models.FloatField(help_text="Minimum ideal humidity percentage")
    ideal_humidity_max = models.FloatField(help_text="Maximum ideal humidity percentage")
    min_rainfall = models.FloatField(help_text="Minimum annual rainfall in mm")
    max_rainfall = models.FloatField(help_text="Maximum annual rainfall in mm")
    growing_period = models.IntegerField(help_text="Growing period in days")
    soil_ph_min = models.FloatField(default=6.0)
    soil_ph_max = models.FloatField(default=7.5)
    nitrogen_requirement = models.FloatField(help_text="Nitrogen requirement in kg/hectare")
    phosphorus_requirement = models.FloatField(help_text="Phosphorus requirement in kg/hectare")
    potassium_requirement = models.FloatField(help_text="Potassium requirement in kg/hectare")
    description = models.TextField(blank=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return self.get_name_display()


class Location(models.Model):
    """Model for farmer location"""
    latitude = models.FloatField()
    longitude = models.FloatField()
    location_name = models.CharField(max_length=200)
    district = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, default='India')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('latitude', 'longitude')
    
    def __str__(self):
        return f"{self.location_name} ({self.latitude}, {self.longitude})"


class WeatherData(models.Model):
    """Model for weather data"""
    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='weather_data')
    temperature = models.FloatField()
    humidity = models.FloatField()
    rainfall = models.FloatField(default=0)
    wind_speed = models.FloatField(default=0)
    wind_direction = models.CharField(max_length=10, blank=True)
    pressure = models.FloatField(default=0)
    uv_index = models.FloatField(default=0)
    soil_moisture = models.FloatField(default=0)
    soil_ph = models.FloatField(default=7.0)
    recorded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-recorded_at']
    
    def __str__(self):
        return f"Weather at {self.location} - {self.recorded_at}"


class FarmingPlan(models.Model):
    """Model for farming plans"""
    STATUS_CHOICES = [
        ('planning', 'Planning'),
        ('active', 'Active'),
        ('completed', 'Completed'),
    ]
    
    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='farming_plans')
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE)
    area_in_hectares = models.FloatField()
    soil_type = models.CharField(max_length=100)
    soil_fertility = models.CharField(max_length=50, choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High')])
    planting_date = models.DateField()
    expected_harvest_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='planning')
    irrigation_available = models.BooleanField(default=True)
    fertilizer_used = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.crop.get_name_display()} at {self.location} - {self.planting_date}"


class YieldPrediction(models.Model):
    """Model for yield predictions"""
    farming_plan = models.OneToOneField(FarmingPlan, on_delete=models.CASCADE, related_name='yield_prediction')
    predicted_yield = models.FloatField(help_text="Predicted yield in quintals/hectare")
    confidence_score = models.FloatField(default=0.85, help_text="Confidence score between 0-1")
    factors_considered = models.JSONField(default=dict)
    predicted_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Yield prediction for {self.farming_plan}"


class CropAdvisory(models.Model):
    """Model for crop advisory recommendations"""
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]
    
    farming_plan = models.ForeignKey(FarmingPlan, on_delete=models.CASCADE, related_name='advisories')
    title = models.CharField(max_length=200)
    description = models.TextField()
    recommendation = models.TextField()
    advisory_type = models.CharField(max_length=50, choices=[
        ('irrigation', 'Irrigation'),
        ('fertilizer', 'Fertilizer'),
        ('pesticide', 'Pesticide'),
        ('disease', 'Disease Management'),
        ('weed', 'Weed Management'),
        ('harvesting', 'Harvesting'),
        ('general', 'General'),
    ])
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    action_required = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-priority', '-created_at']
    
    def __str__(self):
        return f"{self.advisory_type.upper()}: {self.title}"


class DiseaseDetection(models.Model):
    """Model for disease and pest detection"""
    farming_plan = models.ForeignKey(FarmingPlan, on_delete=models.CASCADE, related_name='disease_detections')
    disease_name = models.CharField(max_length=200)
    severity = models.CharField(max_length=20, choices=[
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ])
    description = models.TextField()
    treatment = models.TextField()
    prevention = models.TextField()
    detected_date = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.disease_name} - {self.farming_plan.crop.get_name_display()}"


class SystemLog(models.Model):
    """Model for system logs"""
    action = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.action} - {self.timestamp}"


class WeatherAlert(models.Model):
    """Model for weather alerts and notifications"""
    ALERT_TYPES = [
        ('rainfall', 'Rainfall Alert'),
        ('heat', 'Extreme Heat Warning'),
        ('storm', 'Storm/Cyclone Alert'),
        ('forecast', 'Seasonal Forecast Update'),
        ('frost', 'Frost Warning'),
        ('drought', 'Drought Alert'),
    ]
    
    PRIORITY_LEVELS = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='weather_alerts')
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    priority = models.CharField(max_length=20, choices=PRIORITY_LEVELS, default='medium')
    temperature = models.FloatField(null=True, blank=True, help_text="Temperature in Celsius")
    rainfall_amount = models.FloatField(null=True, blank=True, help_text="Rainfall in mm")
    wind_speed = models.FloatField(null=True, blank=True, help_text="Wind speed in km/h")
    humidity = models.FloatField(null=True, blank=True, help_text="Humidity percentage")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_alert_type_display()}: {self.title} - {self.location.location_name}"
