from django.core.management.base import BaseCommand
from advisor.models import WeatherAlert, Location
from datetime import datetime, timedelta
import random


class Command(BaseCommand):
    help = 'Generate sample weather alerts for testing'

    def handle(self, *args, **options):
        # Get all locations
        locations = Location.objects.all()
        if not locations:
            self.stdout.write(
                self.style.ERROR('No locations found. Please run load_locations first.')
            )
            return

        alerts_data = [
            {
                'alert_type': 'rainfall',
                'title': 'Heavy Rainfall Expected',
                'message': 'Heavy rainfall of 50-80mm expected in the next 24 hours. Prepare for irrigation adjustments and ensure proper drainage.',
                'priority': 'high',
                'rainfall_amount': 65.0,
            },
            {
                'alert_type': 'heat',
                'title': 'Extreme Heat Warning',
                'message': 'Temperature expected to reach 42°C tomorrow. Take measures to protect crops from heat stress.',
                'priority': 'critical',
                'temperature': 42.0,
            },
            {
                'alert_type': 'storm',
                'title': 'Cyclone Alert',
                'message': 'Cyclone approaching with winds up to 80 km/h. Secure farming equipment and prepare emergency measures.',
                'priority': 'critical',
                'wind_speed': 80.0,
            },
            {
                'alert_type': 'forecast',
                'title': 'Seasonal Forecast Update',
                'message': 'Monsoon season forecast indicates above-normal rainfall. Plan for increased irrigation and pest management.',
                'priority': 'medium',
            },
            {
                'alert_type': 'rainfall',
                'title': 'Light Rainfall Alert',
                'message': 'Light rainfall of 10-20mm expected. Monitor soil moisture levels.',
                'priority': 'low',
                'rainfall_amount': 15.0,
            },
            {
                'alert_type': 'heat',
                'title': 'Heat Wave Warning',
                'message': 'Heat wave conditions expected for next 3 days with temperatures above 38°C.',
                'priority': 'high',
                'temperature': 40.0,
            },
        ]

        created_count = 0
        for location in locations[:3]:  # Create alerts for first 3 locations
            for alert_data in alerts_data:
                # Create alert with some randomization
                expires_at = datetime.now() + timedelta(days=random.randint(1, 7))
                
                alert, created = WeatherAlert.objects.get_or_create(
                    location=location,
                    alert_type=alert_data['alert_type'],
                    title=alert_data['title'],
                    defaults={
                        'message': alert_data['message'],
                        'priority': alert_data['priority'],
                        'temperature': alert_data.get('temperature'),
                        'rainfall_amount': alert_data.get('rainfall_amount'),
                        'wind_speed': alert_data.get('wind_speed'),
                        'expires_at': expires_at,
                    }
                )
                
                if created:
                    created_count += 1
                    self.stdout.write(
                        self.style.SUCCESS(f'Created alert: {alert.title} for {location.location_name}')
                    )

        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {created_count} weather alerts!')
        )