import numpy as np
from datetime import datetime, timedelta
from ..models import YieldPrediction
from ..models import FarmingPlan, WeatherData


class YieldPredictor:
    """
    Machine Learning model for crop yield prediction
    Uses multiple factors: weather, soil, crop characteristics, and historical data
    """
    
    def __init__(self):
        self.base_yield = 50  # Base yield in quintals/hectare
        self.weather_weight = 0.3
        self.soil_weight = 0.25
        self.management_weight = 0.25
        self.historical_weight = 0.2
    
    def predict_yield(self, farming_plan):
        """Predict yield for a farming plan"""
        try:
            # Get factors
            weather_score = self._calculate_weather_score(farming_plan)
            soil_score = self._calculate_soil_score(farming_plan)
            management_score = self._calculate_management_score(farming_plan)
            historical_score = self._calculate_historical_score(farming_plan.crop)
            
            # Calculate weighted yield
            predicted_yield = (
                weather_score * self.weather_weight +
                soil_score * self.soil_weight +
                management_score * self.management_weight +
                historical_score * self.historical_weight
            ) * self.base_yield * self._get_crop_yield_multiplier(farming_plan.crop)
            
            # Calculate confidence score
            confidence = self._calculate_confidence(farming_plan)
            
            # Store prediction
            factors = {
                'weather_score': weather_score,
                'soil_score': soil_score,
                'management_score': management_score,
                'historical_score': historical_score,
            }
            
            prediction, created = YieldPrediction.objects.update_or_create(
                farming_plan=farming_plan,
                defaults={
                    'predicted_yield': max(0, predicted_yield),
                    'confidence_score': confidence,
                    'factors_considered': factors,
                }
            )
            
            return prediction
        except Exception as e:
            print(f"Error in yield prediction: {str(e)}")
            return None
    
    def _calculate_weather_score(self, farming_plan):
        """Calculate weather score (0-1)"""
        try:
            weather_data = WeatherData.objects.filter(
                location=farming_plan.location
            ).order_by('-recorded_at')[:30]
            
            if not weather_data:
                return 0.7  # Default if no data
            
            crop = farming_plan.crop
            temp_ideal = (crop.ideal_temp_min + crop.ideal_temp_max) / 2
            humidity_ideal = (crop.ideal_humidity_min + crop.ideal_humidity_max) / 2
            
            temp_scores = []
            humidity_scores = []
            
            for data in weather_data:
                # Temperature score
                temp_diff = abs(data.temperature - temp_ideal)
                temp_score = max(0, 1 - (temp_diff / 10))
                temp_scores.append(temp_score)
                
                # Humidity score
                humidity_diff = abs(data.humidity - humidity_ideal)
                humidity_score = max(0, 1 - (humidity_diff / 30))
                humidity_scores.append(humidity_score)
            
            overall_score = (np.mean(temp_scores) * 0.5 + np.mean(humidity_scores) * 0.5)
            return overall_score
        except Exception as e:
            print(f"Error calculating weather score: {str(e)}")
            return 0.7
    
    def _calculate_soil_score(self, farming_plan):
        """Calculate soil score (0-1)"""
        score = 0.5
        
        # Soil fertility impact
        fertility_map = {'low': 0.6, 'medium': 0.85, 'high': 1.0}
        score = fertility_map.get(farming_plan.soil_fertility, 0.7)
        
        # Adjust for crop requirements
        if farming_plan.crop.soil_ph_min <= 7.0 <= farming_plan.crop.soil_ph_max:
            score *= 1.1
        
        return min(1.0, score)
    
    def _calculate_management_score(self, farming_plan):
        """Calculate farm management score (0-1)"""
        score = 0.7
        
        if farming_plan.irrigation_available:
            score += 0.15
        
        if farming_plan.fertilizer_used:
            score += 0.1
        
        return min(1.0, score)
    
    def _calculate_historical_score(self, crop):
        """Calculate score based on historical crop performance"""
        try:
            avg_yield = YieldPrediction.objects.filter(
                farming_plan__crop=crop
            ).values_list('predicted_yield', flat=True)
            
            if avg_yield:
                return min(1.0, np.mean(list(avg_yield)) / 70)
            return 0.75
        except:
            return 0.75
    
    def _calculate_confidence(self, farming_plan):
        """Calculate confidence score (0-1)"""
        confidence = 0.8
        
        # Reduce confidence if no weather data
        weather_count = WeatherData.objects.filter(location=farming_plan.location).count()
        if weather_count < 5:
            confidence -= 0.1
        
        return max(0.5, min(1.0, confidence))
    
    def _get_crop_yield_multiplier(self, crop):
        """Get yield multiplier for different crops"""
        multipliers = {
            'rice': 1.0,
            'wheat': 0.95,
            'corn': 1.05,
            'cotton': 0.8,
            'sugarcane': 1.2,
            'potato': 0.85,
        }
        return multipliers.get(crop.name, 0.9)
