from django.core.management.base import BaseCommand
from advisor.models import Location


class Command(BaseCommand):
    help = 'Load initial location data into database'

    def handle(self, *args, **options):
        locations_data = [
            {
                'latitude': 28.6139,
                'longitude': 77.2090,
                'location_name': 'New Delhi',
                'district': 'New Delhi',
                'state': 'Delhi',
                'country': 'India',
            },
            {
                'latitude': 19.0760,
                'longitude': 72.8777,
                'location_name': 'Mumbai',
                'district': 'Mumbai',
                'state': 'Maharashtra',
                'country': 'India',
            },
            {
                'latitude': 13.0827,
                'longitude': 80.2707,
                'location_name': 'Chennai',
                'district': 'Chennai',
                'state': 'Tamil Nadu',
                'country': 'India',
            },
            {
                'latitude': 22.5726,
                'longitude': 88.3639,
                'location_name': 'Kolkata',
                'district': 'Kolkata',
                'state': 'West Bengal',
                'country': 'India',
            },
            {
                'latitude': 12.9716,
                'longitude': 77.5946,
                'location_name': 'Bangalore',
                'district': 'Bangalore',
                'state': 'Karnataka',
                'country': 'India',
            },
            {
                'latitude': 18.5204,
                'longitude': 73.8567,
                'location_name': 'Pune',
                'district': 'Pune',
                'state': 'Maharashtra',
                'country': 'India',
            },
            {
                'latitude': 26.8467,
                'longitude': 80.9462,
                'location_name': 'Lucknow',
                'district': 'Lucknow',
                'state': 'Uttar Pradesh',
                'country': 'India',
            },
            {
                'latitude': 21.1458,
                'longitude': 79.0882,
                'location_name': 'Nagpur',
                'district': 'Nagpur',
                'state': 'Maharashtra',
                'country': 'India',
            },
            {
                'latitude': 23.2599,
                'longitude': 77.4126,
                'location_name': 'Bhopal',
                'district': 'Bhopal',
                'state': 'Madhya Pradesh',
                'country': 'India',
            },
            {
                'latitude': 30.7333,
                'longitude': 76.7794,
                'location_name': 'Chandigarh',
                'district': 'Chandigarh',
                'state': 'Chandigarh',
                'country': 'India',
            },
        ]

        for location_data in locations_data:
            location, created = Location.objects.get_or_create(
                latitude=location_data['latitude'],
                longitude=location_data['longitude'],
                defaults=location_data
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'Created location: {location.location_name}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Location already exists: {location.location_name}')
                )

        self.stdout.write(
            self.style.SUCCESS('Successfully loaded location data!')
        )