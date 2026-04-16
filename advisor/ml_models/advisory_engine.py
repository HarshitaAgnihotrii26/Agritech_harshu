from datetime import datetime, timedelta
from ..models import CropAdvisory, WeatherData, FarmingPlan


class AdvisoryEngine:
    """
    Advisory generation engine using rule-based system
    Generates recommendations based on weather, soil, crop stage, etc.
    """
    
    def generate_advisories(self, farming_plan):
        """Generate advisories for a farming plan"""
        advisories = []
        
        # Clear old advisories
        CropAdvisory.objects.filter(farming_plan=farming_plan).delete()
        
        # Generate advisories based on different factors
        advisories.extend(self._generate_weather_advisories(farming_plan))
        advisories.extend(self._generate_irrigation_advisories(farming_plan))
        advisories.extend(self._generate_fertilizer_advisories(farming_plan))
        advisories.extend(self._generate_disease_advisories(farming_plan))
        advisories.extend(self._generate_harvest_advisories(farming_plan))
        
        return advisories
    
    def _generate_weather_advisories(self, farming_plan):
        """Generate advisories based on weather conditions"""
        advisories = []
        try:
            latest_weather = WeatherData.objects.filter(
                location=farming_plan.location
            ).order_by('-recorded_at').first()
            
            if not latest_weather:
                return advisories
            
            crop = farming_plan.crop
            
            # Temperature advisory
            if latest_weather.temperature < crop.ideal_temp_min - 5:
                advisory = CropAdvisory.objects.create(
                    farming_plan=farming_plan,
                    title='Temperature Alert - Too Cold',
                    description=f'Current temperature {latest_weather.temperature}°C is significantly below ideal range ({crop.ideal_temp_min}-{crop.ideal_temp_max}°C)',
                    recommendation='Provide frost protection if available. Monitor crop closely for frost damage.',
                    advisory_type='general',
                    priority='high',
                    action_required=True
                )
                advisories.append(advisory)
            
            elif latest_weather.temperature > crop.ideal_temp_max + 5:
                advisory = CropAdvisory.objects.create(
                    farming_plan=farming_plan,
                    title='Temperature Alert - Too Hot',
                    description=f'Current temperature {latest_weather.temperature}°C exceeds ideal range ({crop.ideal_temp_min}-{crop.ideal_temp_max}°C)',
                    recommendation='Increase irrigation frequency. Provide shade if possible.',
                    advisory_type='irrigation',
                    priority='high',
                    action_required=True
                )
                advisories.append(advisory)
            
            # Humidity advisory
            if latest_weather.humidity > crop.ideal_humidity_max + 20:
                advisory = CropAdvisory.objects.create(
                    farming_plan=farming_plan,
                    title='High Humidity Warning',
                    description=f'Humidity {latest_weather.humidity}% is high, which increases disease risk',
                    recommendation='Improve ventilation. Monitor for fungal diseases. Apply preventive fungicides if needed.',
                    advisory_type='disease',
                    priority='medium',
                    action_required=True
                )
                advisories.append(advisory)
            
            # Rainfall advisory
            if latest_weather.rainfall > 100:
                advisory = CropAdvisory.objects.create(
                    farming_plan=farming_plan,
                    title='Heavy Rainfall Alert',
                    description=f'Heavy rainfall of {latest_weather.rainfall}mm recorded',
                    recommendation='Ensure proper drainage. Check for waterlogging. Monitor crop for flood damage.',
                    advisory_type='general',
                    priority='high',
                    action_required=True
                )
                advisories.append(advisory)
        
        except Exception as e:
            print(f"Error in weather advisories: {str(e)}")
        
        return advisories
    
    def _generate_irrigation_advisories(self, farming_plan):
        """Generate irrigation advisories"""
        advisories = []
        try:
            days_since_planted = (datetime.now().date() - farming_plan.planting_date).days
            
            if not farming_plan.irrigation_available:
                advisory = CropAdvisory.objects.create(
                    farming_plan=farming_plan,
                    title='Irrigation Not Available',
                    description='No irrigation facility recorded for this farm',
                    recommendation='Rely on rainfall. Monitor soil moisture closely. Plan rainwater harvesting.',
                    advisory_type='irrigation',
                    priority='medium'
                )
                advisories.append(advisory)
            else:
                # Suggest irrigation schedule based on crop growth stage
                crop = farming_plan.crop
                
                if 0 <= days_since_planted <= 30:
                    advisory = CropAdvisory.objects.create(
                        farming_plan=farming_plan,
                        title='Initial Growth Stage - Light Irrigation',
                        description='Crop is in initial growth stage',
                        recommendation='Provide light, frequent irrigation. Maintain 50-60% soil moisture.',
                        advisory_type='irrigation',
                        priority='medium'
                    )
                    advisories.append(advisory)
                
                elif 30 < days_since_planted <= 60:
                    advisory = CropAdvisory.objects.create(
                        farming_plan=farming_plan,
                        title='Vegetative Growth - Regular Irrigation',
                        description='Crop is in active vegetative growth phase',
                        recommendation='Increase irrigation. Maintain 60-70% soil moisture. Irrigate every 7-10 days.',
                        advisory_type='irrigation',
                        priority='high',
                        action_required=True
                    )
                    advisories.append(advisory)
                
                elif 60 < days_since_planted <= crop.growing_period * 0.7:
                    advisory = CropAdvisory.objects.create(
                        farming_plan=farming_plan,
                        title='Critical Growth Phase - Optimal Irrigation',
                        description='Crop is in critical stage requiring optimal water',
                        recommendation='Maintain consistent irrigation. Water requirement is highest now. Avoid water stress.',
                        advisory_type='irrigation',
                        priority='high',
                        action_required=True
                    )
                    advisories.append(advisory)
        
        except Exception as e:
            print(f"Error in irrigation advisories: {str(e)}")
        
        return advisories
    
    def _generate_fertilizer_advisories(self, farming_plan):
        """Generate fertilizer and nutrition advisories"""
        advisories = []
        try:
            days_since_planted = (datetime.now().date() - farming_plan.planting_date).days
            crop = farming_plan.crop
            
            if 0 <= days_since_planted <= 20:
                advisory = CropAdvisory.objects.create(
                    farming_plan=farming_plan,
                    title='Initial Nutrition Application',
                    description='Planting stage - basal nutrients needed',
                    recommendation=f'Apply Phosphorus and Potassium before planting: P={crop.phosphorus_requirement*0.3:.0f} kg/ha, K={crop.potassium_requirement*0.3:.0f} kg/ha',
                    advisory_type='fertilizer',
                    priority='high',
                    action_required=True
                )
                advisories.append(advisory)
            
            elif 20 < days_since_planted <= 45:
                advisory = CropAdvisory.objects.create(
                    farming_plan=farming_plan,
                    title='First Nitrogen Application',
                    description='Early vegetative growth - nitrogen important',
                    recommendation=f'Apply 1st dose of Nitrogen: {crop.nitrogen_requirement*0.4:.0f} kg/ha via Urea or DAP',
                    advisory_type='fertilizer',
                    priority='high',
                    action_required=True
                )
                advisories.append(advisory)
            
            elif 45 < days_since_planted <= 70:
                advisory = CropAdvisory.objects.create(
                    farming_plan=farming_plan,
                    title='Second Nitrogen Application',
                    description='Active vegetative growth phase',
                    recommendation=f'Apply 2nd dose of Nitrogen: {crop.nitrogen_requirement*0.35:.0f} kg/ha via Ammonium Nitrate or Urea',
                    advisory_type='fertilizer',
                    priority='high',
                    action_required=True
                )
                advisories.append(advisory)
            
            elif 70 < days_since_planted <= crop.growing_period * 0.7:
                advisory = CropAdvisory.objects.create(
                    farming_plan=farming_plan,
                    title='Third Nitrogen Application',
                    description='Heading/flowering stage approaching',
                    recommendation=f'Apply 3rd dose of Nitrogen: {crop.nitrogen_requirement*0.25:.0f} kg/ha',
                    advisory_type='fertilizer',
                    priority='medium'
                )
                advisories.append(advisory)
        
        except Exception as e:
            print(f"Error in fertilizer advisories: {str(e)}")
        
        return advisories
    
    def _generate_disease_advisories(self, farming_plan):
        """Generate disease and pest management advisories"""
        advisories = []
        try:
            crop = farming_plan.crop
            days_since_planted = (datetime.now().date() - farming_plan.planting_date).days
            
            # Generic disease prevention advisories based on crop growth stage
            disease_advisories = {
                'rice': [
                    ('Blast disease risk increases in high humidity', 40, 80, 'high', True),
                    ('Brown spot on leaves - check for deficiency', 60, 100, 'medium', False),
                    ('Blast control: Reduce N, improve drainage', 35, 75, 'high', True),
                ],
                'wheat': [
                    ('Rust diseases likely in cool, wet conditions', 45, 90, 'high', True),
                    ('Septoria leaf blotch - improve air circulation', 50, 85, 'medium', False),
                ],
                'cotton': [
                    ('Bollworm monitoring essential', 60, 120, 'high', True),
                    ('Leaf curl virus - control whitefly', 40, 90, 'high', True),
                ],
            }
            
            if crop.name in disease_advisories:
                for disease, start_day, end_day, priority, action in disease_advisories[crop.name]:
                    if start_day <= days_since_planted <= end_day:
                        advisory = CropAdvisory.objects.create(
                            farming_plan=farming_plan,
                            title=f'Disease Alert - {disease}',
                            description=f'Conditions favorable for {disease}',
                            recommendation='Monitor crop daily. Use recommended fungicides/pesticides if threshold exceeded.',
                            advisory_type='disease',
                            priority=priority,
                            action_required=action
                        )
                        advisories.append(advisory)
        
        except Exception as e:
            print(f"Error in disease advisories: {str(e)}")
        
        return advisories
    
    def _generate_harvest_advisories(self, farming_plan):
        """Generate harvest advisories"""
        advisories = []
        try:
            days_remaining = (farming_plan.expected_harvest_date - datetime.now().date()).days
            crop = farming_plan.crop
            
            if days_remaining <= 14 and days_remaining > 0:
                advisory = CropAdvisory.objects.create(
                    farming_plan=farming_plan,
                    title='Harvest Preparation',
                    description=f'Harvest in {days_remaining} days',
                    recommendation='Prepare harvesting equipment. Plan labor. Arrange for threshing/processing.',
                    advisory_type='harvesting',
                    priority='high',
                    action_required=True
                )
                advisories.append(advisory)
            
            elif days_remaining <= 0:
                advisory = CropAdvisory.objects.create(
                    farming_plan=farming_plan,
                    title='Harvest Time',
                    description='Crop is ready for harvest',
                    recommendation='Harvest immediately. Check moisture content. Arrange transportation for sale.',
                    advisory_type='harvesting',
                    priority='urgent',
                    action_required=True
                )
                advisories.append(advisory)
        
        except Exception as e:
            print(f"Error in harvest advisories: {str(e)}")
        
        return advisories
