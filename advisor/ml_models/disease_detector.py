import numpy as np
from datetime import datetime, timedelta
from ..models import DiseaseDetection, WeatherData, FarmingPlan


class DiseaseDetector:
    """
    Disease and pest detection system using environmental factors and historical data
    Identifies conditions favorable for specific diseases/pests
    """
    
    # Disease profiles with optimal conditions and management
    DISEASE_PROFILES = {
        'rice': {
            'blast': {
                'optimal_temp': (25, 30),
                'optimal_humidity': (85, 100),
                'condition': 'Cool, wet weather with high humidity',
                'treatment': 'Apply Tricyclazole or Propiconazole. Use resistant varieties.',
                'prevention': 'Improve drainage. Reduce excess Nitrogen. Maintain proper spacing.',
            },
            'brown_spot': {
                'optimal_temp': (25, 32),
                'optimal_humidity': (90, 100),
                'condition': 'High humidity and poor soil fertility',
                'treatment': 'Apply Mancozeb or Chlorothalonil. Apply Zinc and Potassium.',
                'prevention': 'Ensure proper drainage. Apply recommended fertilizers.',
            },
            'sheath_blight': {
                'optimal_temp': (25, 30),
                'optimal_humidity': (80, 90),
                'condition': 'Warm, humid weather with dense crop',
                'treatment': 'Apply Carbendazim or Tebuconazole. Remove infected tillers.',
                'prevention': 'Reduce Nitrogen. Improve spacing. Control weed.',
            },
        },
        'wheat': {
            'rust': {
                'optimal_temp': (15, 20),
                'optimal_humidity': (85, 100),
                'condition': 'Cool weather with high humidity',
                'treatment': 'Apply Propiconazole or Hexaconazole. Use resistant varieties.',
                'prevention': 'Monitor regularly. Ensure good air circulation.',
            },
            'powdery_mildew': {
                'optimal_temp': (15, 25),
                'optimal_humidity': (60, 80),
                'condition': 'Cool, dry weather with high humidity in mornings',
                'treatment': 'Apply Sulphur dust or Propiconazole.',
                'prevention': 'Ensure proper spacing. Improve ventilation.',
            },
        },
        'cotton': {
            'bollworm': {
                'optimal_temp': (26, 34),
                'optimal_humidity': (50, 80),
                'condition': 'Warm weather with moderate humidity',
                'treatment': 'Apply recommended insecticides. Use BT cotton varieties.',
                'prevention': 'Scout for eggs and larvae regularly. Implement IPM.',
            },
            'leaf_curl': {
                'optimal_temp': (28, 32),
                'optimal_humidity': (60, 80),
                'condition': 'Warm weather - whitefly vectors active',
                'treatment': 'Control whitefly with Imidacloprid or Thiamethoxam.',
                'prevention': 'Control weed hosts. Use yellow sticky traps.',
            },
        },
    }
    
    def detect_diseases(self, farming_plan):
        """Detect potential diseases for a farming plan"""
        diseases = []
        
        try:
            crop_name = farming_plan.crop.name
            
            if crop_name not in self.DISEASE_PROFILES:
                return diseases
            
            # Get recent weather data
            weather_data = WeatherData.objects.filter(
                location=farming_plan.location
            ).order_by('-recorded_at')[:20]
            
            if not weather_data:
                return diseases
            
            # Analyze conditions
            avg_temp = np.mean([w.temperature for w in weather_data])
            avg_humidity = np.mean([w.humidity for w in weather_data])
            days_since_planted = (datetime.now().date() - farming_plan.planting_date).days
            
            # Check each disease for this crop
            for disease_name, profile in self.DISEASE_PROFILES[crop_name].items():
                severity = self._calculate_disease_risk(
                    avg_temp, avg_humidity, profile, days_since_planted
                )
                
                if severity > 0:
                    # Check if already detected
                    existing = DiseaseDetection.objects.filter(
                        farming_plan=farming_plan,
                        disease_name=disease_name,
                        is_active=True
                    ).first()
                    
                    if existing:
                        # Update severity
                        if severity > 2:
                            existing.severity = 'critical'
                        elif severity > 1.5:
                            existing.severity = 'high'
                        existing.save()
                    else:
                        # Create new detection
                        severity_map = {
                            'low': severity < 0.8,
                            'medium': 0.8 <= severity < 1.5,
                            'high': 1.5 <= severity < 2,
                            'critical': severity >= 2,
                        }
                        
                        severity_label = [k for k, v in severity_map.items() if v][0]
                        
                        disease = DiseaseDetection.objects.create(
                            farming_plan=farming_plan,
                            disease_name=disease_name.replace('_', ' ').title(),
                            severity=severity_label,
                            description=f'{profile["condition"]} conditions detected. Risk level: {severity_label}',
                            treatment=profile['treatment'],
                            prevention=profile['prevention'],
                        )
                        diseases.append(disease)
        
        except Exception as e:
            print(f"Error in disease detection: {str(e)}")
        
        return diseases
    
    def _calculate_disease_risk(self, temp, humidity, profile, days_since_planted):
        """Calculate disease risk score (0-3)"""
        risk_score = 0
        
        # Temperature favorability
        temp_min, temp_max = profile['optimal_temp']
        temp_optimal = (temp_min + temp_max) / 2
        temp_diff = abs(temp - temp_optimal)
        
        if temp_diff < 3:
            risk_score += 1.5
        elif temp_diff < 8:
            risk_score += 0.8
        
        # Humidity favorability
        humidity_min, humidity_max = profile['optimal_humidity']
        humidity_optimal = (humidity_min + humidity_max) / 2
        
        if humidity_min <= humidity <= humidity_max:
            risk_score += 1.2
        elif humidity > humidity_min - 10:
            risk_score += 0.5
        
        # Growth stage consideration
        if 30 <= days_since_planted <= 90:
            risk_score *= 1.2
        
        return min(3.0, risk_score)
    
    def get_disease_recommendations(self, disease_detection):
        """Get detailed recommendations for a detected disease"""
        recommendations = {
            'immediate_actions': [],
            'medium_term': [],
            'long_term': [],
        }
        
        severity = disease_detection.severity
        
        if severity in ['high', 'critical']:
            recommendations['immediate_actions'].append('Monitor crop daily')
            recommendations['immediate_actions'].append('Scout affected areas')
            recommendations['immediate_actions'].append('Prepare pesticides')
            recommendations['immediate_actions'].append(disease_detection.treatment)
        
        recommendations['medium_term'].append('Maintain crop hygiene')
        recommendations['medium_term'].append('Improve air circulation')
        recommendations['medium_term'].append('Optimize irrigation')
        
        recommendations['long_term'].extend(disease_detection.prevention.split('. '))
        
        return recommendations
    
    def generate_integrated_pest_management(self, farming_plan):
        """Generate comprehensive IPM strategy"""
        strategy = {
            'cultural': [],
            'biological': [],
            'chemical': [],
            'monitoring': [],
        }
        
        try:
            crop_name = farming_plan.crop.name
            
            # Cultural practices
            strategy['cultural'] = [
                'Rotate crops annually',
                'Remove infected plant debris',
                'Use clean seeds',
                'Maintain proper spacing',
                'Ensure good drainage',
                'Control weeds',
            ]
            
            # Biological control
            if crop_name == 'cotton':
                strategy['biological'] = [
                    'Use Bt cotton varieties',
                    'Encourage natural predators',
                    'Use pheromone traps',
                ]
            elif crop_name == 'rice':
                strategy['biological'] = [
                    'Maintain fish in paddy',
                    'Encourage beneficial insects',
                    'Use light traps at night',
                ]
            
            # Monitoring
            strategy['monitoring'] = [
                'Weekly field scouting',
                'Monitor weather conditions',
                'Check for pest thresholds',
                'Track disease symptoms',
            ]
            
        except Exception as e:
            print(f"Error generating IPM: {str(e)}")
        
        return strategy
