from django import forms
from .models import FarmingPlan, Location, WeatherData, CropAdvisory

class LocationForm(forms.ModelForm):
    """Form for adding locations"""
    class Meta:
        model = Location
        fields = ['latitude', 'longitude', 'location_name', 'district', 'state']
        widgets = {
            'latitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001', 'placeholder': 'e.g., 28.7041'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001', 'placeholder': 'e.g., 77.1025'}),
            'location_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Delhi'}),
            'district': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., South Delhi'}),
            'state': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Delhi'}),
        }


class FarmingPlanForm(forms.ModelForm):
    """Form for creating and updating farming plans"""
    class Meta:
        model = FarmingPlan
        fields = ['crop', 'area_in_hectares', 'soil_type', 'soil_fertility', 
                  'planting_date', 'expected_harvest_date', 'irrigation_available', 
                  'fertilizer_used', 'notes']
        widgets = {
            'crop': forms.Select(attrs={'class': 'form-control'}),
            'area_in_hectares': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'e.g., 5.5'}),
            'soil_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Loamy soil'}),
            'soil_fertility': forms.Select(attrs={'class': 'form-control'}),
            'planting_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'expected_harvest_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'irrigation_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'fertilizer_used': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., DAP, Urea'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Additional notes...'}),
        }


class WeatherDataForm(forms.ModelForm):
    """Form for weather data input"""
    class Meta:
        model = WeatherData
        fields = ['temperature', 'humidity', 'rainfall', 'wind_speed', 'soil_moisture', 'soil_ph']
        widgets = {
            'temperature': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': 'Temperature in °C'}),
            'humidity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'min': '0', 'max': '100', 'placeholder': 'Humidity in %'}),
            'rainfall': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': 'Rainfall in mm'}),
            'wind_speed': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': 'Wind speed in km/h'}),
            'soil_moisture': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': 'Soil moisture in %'}),
            'soil_ph': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'min': '3', 'max': '11', 'placeholder': 'Soil pH'}),
        }


class CropAdvisoryForm(forms.ModelForm):
    """Form for generating crop advisories"""
    class Meta:
        model = CropAdvisory
        fields = ['title', 'description', 'recommendation', 'advisory_type', 'priority']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Advisory title'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Describe the situation...'}),
            'recommendation': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Your recommendation...'}),
            'advisory_type': forms.Select(attrs={'class': 'form-control'}),
            'priority': forms.Select(attrs={'class': 'form-control'}),
        }
